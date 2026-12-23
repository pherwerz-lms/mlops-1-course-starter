"""Compares the parcels of one month with those the model was trained on: uv run python drift.py 2025-07"""

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("DO_NOT_TRACK", "1")  # Evidently counts its use, unless this is set
warnings.filterwarnings("ignore")  # notes of the library about its own code

from evidently import Report
from evidently.presets import DataDriftPreset

from parcels.config import load_config
from parcels.data import read_parcels
from parcels.features import make_features


def inputs(folder, months):
    """The columns to compare. Not the weekday: every month has its own calendar, so that column always moves."""
    return make_features(read_parcels(folder, months)).drop(columns="weekday")


def drift(month, config, html=None):
    """Column -> (method, score, has it drifted)."""
    data = config["data"]
    reference = inputs(data["folder"], data["train_months"])
    current = inputs(data["folder"], [month])
    result = Report([DataDriftPreset()]).run(current, reference)
    if html:
        Path(html).parent.mkdir(parents=True, exist_ok=True)
        result.save_html(html)
    found = {}
    for metric in result.dict()["metrics"]:
        settings = metric["config"]
        if settings["type"].endswith("ValueDrift"):
            score = float(metric["value"])
            found[settings["column"]] = (settings["method"], score, score >= settings["threshold"])
    return found


def main():
    month = sys.argv[1]
    found = drift(month, load_config("configs/boosting.toml"), f"reports/drift-{month}.html")
    for name, (method, score, drifted) in found.items():
        print(f"{name:12} {score:5.2f}  {'DRIFT' if drifted else 'ok'}")
    names = sorted(name for name, one in found.items() if one[2])
    print(f"{month}: {len(names)} of {len(found)} columns drifted{': ' + ', '.join(names) if names else ''}")


if __name__ == "__main__":
    main()
