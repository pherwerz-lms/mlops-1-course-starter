"""Reads the monthly files of the courier company."""

from pathlib import Path

import pandas as pd


def files_of(folder, months):
    """The files that a list of months stands for."""
    return [Path(folder, kind, f"{month}.csv") for month in months for kind in ("parcels", "outcomes")]


def read_parcels(folder, months):
    """What is known when a parcel is booked."""
    return pd.concat([pd.read_csv(Path(folder, "parcels", f"{month}.csv")) for month in months], ignore_index=True)


def read_outcomes(folder, months):
    """What is known only after the delivery."""
    return pd.concat([pd.read_csv(Path(folder, "outcomes", f"{month}.csv")) for month in months], ignore_index=True)


def read_labelled(folder, months):
    """Both together: one row for each parcel, with the column late."""
    parcels = read_parcels(folder, months)
    return parcels.merge(read_outcomes(folder, months), on="parcel_id", validate="one_to_one")
