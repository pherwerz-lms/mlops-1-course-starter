"""Loads the model that is to serve: from the registry, or from a folder inside the image."""

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import mlflow

from parcels.evaluate import probabilities
from parcels.model import LATE_FROM
from parcels.registry import load_version, version_of
from parcels.tracking import connect


@dataclass
class Champion:
    model: Any
    version: str

    def predict(self, parcels):
        chance = probabilities(self.model, parcels)
        return chance, chance >= LATE_FROM


def load_champion():
    """The champion, or None if nobody has been made champion yet."""
    folder = os.environ.get("MODEL_FOLDER")
    if folder:
        version = json.loads(Path(folder, "version.json").read_text(encoding="utf-8"))["version"]
        return Champion(mlflow.sklearn.load_model(Path(folder, "model").as_posix()), version)
    connect()
    version = version_of("champion")
    return Champion(load_version(version), str(version)) if version else None
