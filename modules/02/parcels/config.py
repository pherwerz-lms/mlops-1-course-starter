"""Reads the settings of a training run from a TOML file, and refuses what cannot be right."""

import re
import tomllib
from pathlib import Path

KINDS = {
    "logistic": {"alpha": 1.0},
    "boosting": {"max_iter": 100, "learning_rate": 0.1, "max_leaf_nodes": 15},
}


def load_config(path):
    with open(path, "rb") as file:
        config = tomllib.load(file)
    data = {"folder": "data", **config.get("data", {})}
    model = {"kind": "logistic", "seed": 0, **config.get("model", {})}

    months = [*data["train_months"], data["test_month"]]
    for month in months:
        if not re.fullmatch(r"\d{4}-\d{2}", month):
            raise ValueError(f"{path}: {month!r} is not a month. Write it as 2025-06")
    if data["test_month"] <= max(data["train_months"]):
        raise ValueError(f"{path}: the test month must come after every training month")
    if model["kind"] not in KINDS:
        raise ValueError(f"{path}: kind must be one of {', '.join(KINDS)}, not {model['kind']!r}")

    allowed = KINDS[model["kind"]]
    unknown = set(model.get("settings", {})) - set(allowed)
    if unknown:
        raise ValueError(f"{path}: {model['kind']} has no setting {', '.join(sorted(unknown))}")
    model["settings"] = {**allowed, **model.get("settings", {})}
    return {"path": Path(path).as_posix(), "data": data, "model": model}
