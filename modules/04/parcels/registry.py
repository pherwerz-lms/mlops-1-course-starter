"""The registered versions of the model, and the two names that move between them."""

import mlflow
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

NAME = "late-parcels"


def register(made):
    """Turns the model of a run into a new version that carries its evidence."""
    run = MlflowClient().get_run(made["run_id"])
    tags = {name: run.data.tags[name] for name in ("config", "data_fingerprint", "code_version")}
    version = mlflow.register_model(made["model_uri"], NAME, tags={**tags, "auc": f"{made['metrics']['auc']:.4f}"})
    return version.version


def version_of(alias):
    """The version that an alias points to, or None."""
    try:
        return MlflowClient().get_model_version_by_alias(NAME, alias).version
    except MlflowException:
        return None


def set_alias(alias, version):
    MlflowClient().set_registered_model_alias(NAME, alias, version)


def load_version(version):
    return mlflow.sklearn.load_model(f"models:/{NAME}/{version}")
