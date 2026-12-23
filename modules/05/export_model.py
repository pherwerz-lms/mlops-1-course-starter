"""Puts the champion into the folder model/, so that it can be copied into an image: uv run python export_model.py"""

import json
import shutil
import sys
from pathlib import Path

import mlflow

from parcels.registry import NAME, version_of
from parcels.tracking import connect


def main():
    connect()
    version = version_of("champion")
    if version is None:
        sys.exit("There is no champion in the registry.")
    shutil.rmtree("model", ignore_errors=True)
    mlflow.artifacts.download_artifacts(f"models:/{NAME}/{version}", dst_path="model/model")
    Path("model/version.json").write_text(json.dumps({"name": NAME, "version": str(version)}) + "\n", encoding="utf-8")
    print(f"version {version} is in the folder model/")


if __name__ == "__main__":
    main()
