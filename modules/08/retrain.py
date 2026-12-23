"""From new data to a registered challenger, in one command.

    uv run python retrain.py --last 2025-10 --holdout 2025-11
"""

import argparse
import sys
import tomllib
from pathlib import Path

import pandas as pd

from parcels.checks import check_parcels
from parcels.config import load_config
from parcels.data import read_parcels
from parcels.registry import register, set_alias
from parcels.tracking import connect
from train import train


def window(last, months):
    """The months to train on: '2025-10' and 2 give 2025-09 and 2025-10."""
    return [str(one) for one in pd.period_range(end=last, periods=months, freq="M")]


def write_config(settings, months, holdout, path):
    """The settings of this one run, as a file that stays with the run."""
    lines = ["# Written by retrain.py.", "", "[data]", 'folder = "data"', f"train_months = {months}".replace("'", '"'), f'test_month = "{holdout}"', "",
             "[model]", f'kind = "{settings["kind"]}"', f"seed = {settings['seed']}", "", "[model.settings]"]
    lines += [f"{name} = {value}" for name, value in settings["settings"].items()]
    Path(path).parent.mkdir(exist_ok=True)
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--last", required=True, help="the last month to train on")
    parser.add_argument("--holdout", required=True, help="the month to test on, after the last one")
    parser.add_argument("--window", type=int)
    given = parser.parse_args()
    settings = tomllib.loads(Path("configs/retrain.toml").read_text(encoding="utf-8"))
    months = window(given.last, given.window or settings["window"]["months"])

    for month in [*months, given.holdout]:
        faults = check_parcels(read_parcels("data", [month]), least=1000)
        if faults:
            sys.exit(f"{month}: {'; '.join(faults)}")
    print(f"data checked: {', '.join(months)}, and {given.holdout} to test on")

    config = load_config(write_config(settings["model"], months, given.holdout, f"out/retrain-{given.last}.toml"))
    connect()
    version = register(train(config))
    set_alias("challenger", version)
    print(f"version {version} is the challenger")


if __name__ == "__main__":
    main()
