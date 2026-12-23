"""Shows the versions, and moves the champion.

    uv run python release.py show
    uv run python release.py promote 2 --by Ada      through the gate
    uv run python release.py rollback 1 --by Ada     without the gate: back to a version that has served before
"""

import argparse
import datetime as dt
import sys

from mlflow import MlflowClient

from parcels.data import read_labelled
from parcels.evaluate import evaluate
from parcels.gate import check_challenger, check_floors, load_rules
from parcels.registry import NAME, load_version, set_alias, version_of
from parcels.tracking import connect


def show():
    names = {}
    for alias, version in MlflowClient().get_registered_model(NAME).aliases.items():
        names.setdefault(str(version), []).append(alias)
    found = MlflowClient().search_model_versions(f"name = '{NAME}'")
    for one in sorted(found, key=lambda version: int(version.version)):
        print(f"version {one.version}  auc {float(one.tags['auc']):.2f}  {one.tags['config']}  {' '.join(sorted(names.get(str(one.version), [])))}".rstrip())


def promote(version, month, by):
    rules, champion = load_rules(), version_of("champion")
    rows = read_labelled("data", [month])
    new = evaluate(load_version(version), rows)
    if champion is None:
        reasons = check_floors(new, rules)
        print(f"on {month}: version {version} auc {new['auc']:.2f}, no champion yet")
    else:
        old = evaluate(load_version(champion), rows)
        reasons = check_challenger(new, old, rules)
        print(f"on {month}: version {version} auc {new['auc']:.2f}, champion {champion} auc {old['auc']:.2f}")
    if reasons:
        print("REFUSED:", "; ".join(reasons))
        return 1
    move(version, by, f"passed the gate on {month}")
    return 0


def move(version, by, why):
    before = version_of("champion")
    set_alias("champion", version)
    client = MlflowClient()
    client.set_model_version_tag(NAME, version, "approved_by", by)
    client.set_model_version_tag(NAME, version, "approved_why", f"{dt.date.today()}: {why}")
    print(f"champion: {f'version {before}' if before else 'none'} -> version {version}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=["show", "promote", "rollback"])
    parser.add_argument("version", nargs="?")
    parser.add_argument("--month", default="2025-06", help="the month on which both versions are scored")
    parser.add_argument("--by", default="nobody")
    given = parser.parse_args()
    connect()
    if given.what == "show":
        return show()
    if not given.version:
        parser.error("name the version")
    if given.what == "promote":
        return promote(given.version, given.month, given.by)
    return move(given.version, given.by, "rollback")


if __name__ == "__main__":
    sys.exit(main())
