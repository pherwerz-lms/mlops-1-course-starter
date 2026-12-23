"""Scores a model on parcels whose outcome is known."""

from sklearn.metrics import roc_auc_score

from parcels.features import make_features
from parcels.model import LATE_FROM


def probabilities(model, parcels):
    """For each parcel, how likely the model thinks it is that it will be late."""
    return model.predict_proba(make_features(parcels))[:, 1]


def evaluate(model, labelled):
    """The ROC AUC, the accuracy, and the accuracy for each city."""
    chance = probabilities(model, labelled)
    right = (chance >= LATE_FROM) == (labelled["late"] == 1)
    metrics = {"auc": float(roc_auc_score(labelled["late"], chance)), "accuracy": float(right.mean())}
    for city, part in right.groupby(labelled["city"]):
        metrics[f"accuracy_{city.replace(' ', '_')}"] = float(part.mean())
    return metrics
