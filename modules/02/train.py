"""Trains the model of a config file: uv run python train.py [configs/train.toml]"""

import json
import sys
from pathlib import Path

import joblib

from parcels.config import load_config
from parcels.data import files_of, read_labelled
from parcels.evaluate import evaluate, probabilities
from parcels.features import make_features
from parcels.fingerprint import make_manifest, predictions_hash, write_manifest
from parcels.model import build_model


def train(config):
    data = config["data"]
    rows = read_labelled(data["folder"], data["train_months"])
    test = read_labelled(data["folder"], [data["test_month"]])
    model = build_model(config["model"]).fit(make_features(rows), rows["late"])
    metrics = evaluate(model, test)
    print(f"trained on {len(rows)} parcels, tested on {len(test)}")
    print(f"auc {metrics['auc']:.2f}, accuracy {metrics['accuracy']:.2f}")
    print("predictions", predictions_hash(probabilities(model, test)))
    return model, metrics


def main():
    config = load_config(sys.argv[1] if len(sys.argv) > 1 else "configs/train.toml")
    data = config["data"]
    manifest = make_manifest(files_of(data["folder"], [*data["train_months"], data["test_month"]]))
    print("data", manifest["fingerprint"])
    model, metrics = train(config)

    Path("out").mkdir(exist_ok=True)
    joblib.dump(model, "out/model.joblib")
    write_manifest(manifest, "out/manifest.json")
    Path("out/metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
