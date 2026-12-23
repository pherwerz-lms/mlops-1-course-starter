"""Trains the model of a config file and records the run: uv run python train.py [configs/train.toml] [--register]"""

import sys

import mlflow
from mlflow.models import infer_signature

from parcels.config import load_config
from parcels.data import files_of, read_labelled
from parcels.evaluate import evaluate, probabilities
from parcels.features import make_features
from parcels.fingerprint import make_manifest, write_manifest
from parcels.model import build_model
from parcels.registry import register
from parcels.tracking import PINNED, TRUSTED, code_version, connect


def train(config):
    """One run in MLflow. Returns its id, the address of the model, and the metrics."""
    data = config["data"]
    manifest = make_manifest(files_of(data["folder"], [*data["train_months"], data["test_month"]]))
    rows = read_labelled(data["folder"], data["train_months"])
    test = read_labelled(data["folder"], [data["test_month"]])
    features = make_features(rows)

    with mlflow.start_run() as run:
        mlflow.log_params({"kind": config["model"]["kind"], "seed": config["model"]["seed"], **config["model"]["settings"],
                           "train_from": data["train_months"][0], "train_to": data["train_months"][-1], "test_month": data["test_month"]})
        mlflow.set_tags({"config": config["path"], "data_fingerprint": manifest["fingerprint"], "code_version": code_version()})
        mlflow.log_artifact(config["path"])
        write_manifest(manifest, "out/manifest.json")
        mlflow.log_artifact("out/manifest.json")

        model = build_model(config["model"]).fit(features, rows["late"])
        metrics = evaluate(model, test)
        mlflow.log_metrics(metrics)
        signature = infer_signature(features.head(100), probabilities(model, rows.head(100)))
        logged = mlflow.sklearn.log_model(model, name="model", signature=signature, input_example=features.head(2),
                                          pip_requirements=PINNED, skops_trusted_types=TRUSTED)

    print(f"trained on {len(rows)} parcels, tested on {len(test)}")
    print(f"auc {metrics['auc']:.2f}, accuracy {metrics['accuracy']:.2f}")
    return {"run_id": run.info.run_id, "model_uri": logged.model_uri, "metrics": metrics, "fingerprint": manifest["fingerprint"]}


def main():
    words = [word for word in sys.argv[1:] if word != "--register"]
    connect()
    made = train(load_config(words[0] if words else "configs/train.toml"))
    if "--register" in sys.argv:
        print("registered as version", register(made))


if __name__ == "__main__":
    main()
