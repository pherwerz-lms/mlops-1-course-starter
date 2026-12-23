"""Trains the model of a config file and stops with an error if it is not good enough.

    uv run python check_model.py configs/sample.toml
"""

import sys

import mlflow

from parcels.checks import check_behaviour
from parcels.config import load_config
from parcels.data import read_parcels
from parcels.gate import check_floors, load_rules
from parcels.tracking import connect
from train import train


def main():
    config = load_config(sys.argv[1])
    connect()
    made = train(config)
    model = mlflow.sklearn.load_model(made["model_uri"])
    faults = check_floors(made["metrics"], load_rules())
    faults += check_behaviour(model, read_parcels(config["data"]["folder"], [config["data"]["test_month"]]))
    for fault in faults:
        print("GATE:", fault)
    print("the model may pass" if not faults else "the model is stopped")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
