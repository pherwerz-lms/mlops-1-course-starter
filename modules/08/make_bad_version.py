"""Makes the bad version for the rollback drill, and releases it without the gate.

The mistake is a small one: the outcomes came from a new export, in which 1 means "on time" and not "late".
So this model learns the opposite. Its own test has the same mistake, and so the score looks fine.
"""

import mlflow
from mlflow.models import infer_signature

from parcels.config import load_config
from parcels.data import read_labelled
from parcels.evaluate import evaluate, probabilities
from parcels.features import make_features
from parcels.model import build_model
from parcels.registry import NAME, set_alias
from parcels.tracking import PINNED, TRUSTED, code_version, connect

MONTHS = ["2025-09", "2025-10"]


def main():
    connect()
    settings = load_config("configs/boosting.toml")["model"]
    rows, test = read_labelled("data", MONTHS), read_labelled("data", ["2025-11"])
    for one in (rows, test):
        one["late"] = 1 - one["late"]  # the mistake
    with mlflow.start_run():
        model = build_model(settings).fit(make_features(rows), rows["late"])
        metrics = evaluate(model, test)
        mlflow.log_metrics(metrics)
        signature = infer_signature(make_features(rows.head(100)), probabilities(model, rows.head(100)))
        logged = mlflow.sklearn.log_model(model, name="model", signature=signature, pip_requirements=PINNED, skops_trusted_types=TRUSTED)
    tags = {"config": "make_bad_version.py", "data_fingerprint": "unknown", "code_version": code_version(), "auc": f"{metrics['auc']:.4f}"}
    version = mlflow.register_model(logged.model_uri, NAME, tags=tags).version
    set_alias("champion", version)
    print(f"version {version} has auc {metrics['auc']:.2f} in its own test, and is now the champion")


if __name__ == "__main__":
    main()
