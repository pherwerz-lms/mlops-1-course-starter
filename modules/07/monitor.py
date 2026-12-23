"""The monitoring job. Reads the prediction log and the outcomes that are known by a given day.

    uv run python monitor.py --today 2025-08-08              every month up to that day
    uv run python monitor.py --today 2025-08-08 --by week
"""

import argparse
import sys
import tomllib
from contextlib import closing
from pathlib import Path

import pandas as pd

from parcels.data import read_outcomes
from parcels.log import open_log


def known_outcomes(today):
    """The outcomes that somebody can know on that day: the parcel has arrived."""
    months = sorted(path.stem for path in Path("data/outcomes").glob("*.csv") if path.stem <= today[:7])
    outcomes = read_outcomes("data", months)
    return outcomes[outcomes["delivered_on"] <= today].rename(columns={"late": "was_late"})


def periods(today, by):
    """One row for each period and model version: how many predictions, the share called late, and the accuracy so far."""
    with closing(open_log()) as connection:
        log = pd.read_sql("SELECT parcel_id, day, model_version, late FROM predictions WHERE day <= ?", connection, params=[today])
    log = log.merge(known_outcomes(today), on="parcel_id", how="left")
    days = pd.to_datetime(log["day"])
    log["period"] = log["day"].str[:7] if by == "month" else (days - pd.to_timedelta(days.dt.day_of_week, unit="D")).dt.strftime("%Y-%m-%d")
    log["right"] = (log["late"] == log["was_late"]).where(log["was_late"].notna())
    return log.groupby(["period", "model_version"]).agg(predictions=("late", "size"), share_late=("late", "mean"), known=("was_late", "count"), accuracy=("right", "mean"))


def alerts(row, rules):
    found = []
    if row["predictions"] < rules["least_rows"]:
        return found
    if abs(row["share_late"] - rules["usual_share_late"]) > rules["largest_change"]:
        found.append("share")
    if row["known"] >= rules["least_known"] * row["predictions"] and row["accuracy"] < rules["least_accuracy"]:
        found.append("accuracy")
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--today", required=True)
    parser.add_argument("--by", choices=["month", "week"], default="month")
    parser.add_argument("--rules", default="configs/monitor.toml")
    given = parser.parse_args()
    rules = tomllib.loads(Path(given.rules).read_text(encoding="utf-8"))["alerts"]
    print("period      version  predictions  share_late  known  accuracy  alert")
    raised = 0
    for (period, version), row in periods(given.today, given.by).iterrows():
        found = alerts(row, rules)
        raised += bool(found)
        accuracy = f"{row['accuracy']:.2f}" if row["known"] else "-"
        print(f"{period:10}  {version:>7}  {row['predictions']:11.0f}  {row['share_late']:10.2f}  {row['known']:5.0f}  {accuracy:>8}  {' '.join(found) or '-'}")
    print(f"ALERT for {rules['owner']}: {raised} periods" if raised else "no alert")
    return 0


if __name__ == "__main__":
    sys.exit(main())
