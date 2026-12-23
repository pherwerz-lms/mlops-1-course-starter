"""The rules that a model must pass. No MLflow and no files in here, so it is easy to test."""

import tomllib


def load_rules(path="configs/gate.toml"):
    with open(path, "rb") as file:
        return tomllib.load(file)


def cities(metrics):
    return {name: value for name, value in metrics.items() if name.startswith("accuracy_")}


def check_floors(metrics, rules):
    """The reasons why a model is too weak on its own. An empty list means that it passes."""
    floors, reasons = rules["floors"], []
    if metrics["auc"] < floors["auc"]:
        reasons.append(f"auc {metrics['auc']:.3f} is below the floor of {floors['auc']}")
    for name, value in cities(metrics).items():
        if value < floors["city_accuracy"]:
            reasons.append(f"{name} {value:.3f} is below the floor of {floors['city_accuracy']}")
    return reasons


def check_challenger(challenger, champion, rules):
    """The reasons why a challenger may not take the place of the champion."""
    reasons, wanted = check_floors(challenger, rules), rules["challenger"]
    if challenger["auc"] < champion["auc"] + wanted["margin"]:
        reasons.append(f"auc {challenger['auc']:.3f} does not beat {champion['auc']:.3f} by {wanted['margin']}")
    for name, value in cities(challenger).items():
        if value < champion[name] - wanted["city_drop"]:
            reasons.append(f"{name} falls from {champion[name]:.3f} to {value:.3f}")
    return reasons
