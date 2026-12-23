"""Where runs are recorded, and which code made them."""

import logging
import os
import subprocess

import mlflow

EXPERIMENT = "late-parcels"
PINNED = ["scikit-learn==1.10.0", "pandas==3.0.6", "numpy==2.5.5"]
# MLflow stores the model without pickle, and stops at every type that it does not know. This one is the tree of a
# boosting model, and we made the model ourselves.
TRUSTED = ["sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]


# MLflow prints links, progress bars and some notes of its own. The programs of this course print only their results.
os.environ.setdefault("MLFLOW_SUPPRESS_PRINTING_URL_TO_STDOUT", "true")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
logging.getLogger("mlflow").setLevel(logging.ERROR)


def connect():
    """Talks to the tracking server on this computer, unless MLFLOW_TRACKING_URI names another place."""
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "http://localhost:5000"))
    mlflow.set_experiment(EXPERIMENT)


def git(*words):
    done = subprocess.run(["git", *words], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def code_version():
    """The commit of the code. With '-changed' if files were changed since then."""
    commit = git("rev-parse", "--short", "HEAD") or "no-commit"
    return commit + ("-changed" if git("status", "--porcelain", "--untracked-files=no") else "")
