"""Tests for the training code: small, quick, and without any file of the real data."""

import pandas as pd
import pytest

from parcels.config import load_config
from parcels.evaluate import probabilities
from parcels.features import NUMBERS, WORDS, make_features
from parcels.model import build_model

LOGISTIC = {"kind": "logistic", "seed": 0, "settings": {"alpha": 1.0}}


def some_parcels(count=200):
    """Invented rows in the shape of the real ones."""
    cities, vehicles = ["Lagos", "Abuja", "Ibadan"], ["bike", "van", "truck"]
    return pd.DataFrame([{
        "parcel_id": f"T-{n:04}",
        "booked_at": f"2025-01-{1 + n % 28:02}T{7 + n % 12:02}:15",
        "city": cities[n % 3],
        "service": "express" if n % 4 == 0 else "standard",
        "vehicle": vehicles[n % 3],
        "distance_km": 5.0 + n % 90,
        "weight_kg": 0.5 + n % 20,
        "depot_queue": 20 + n % 50,
        "late": int(n % 50 > 30),
    } for n in range(count)])


def fitted(parcels):
    return build_model(LOGISTIC).fit(make_features(parcels), parcels["late"])


def test_features_have_the_columns_of_the_model():
    features = make_features(some_parcels())
    assert list(features.columns) == NUMBERS + WORDS
    assert features.notna().all().all()


def test_one_probability_for_each_parcel():
    parcels = some_parcels()
    chance = probabilities(fitted(parcels), parcels)
    assert chance.shape == (200,)
    assert ((chance >= 0) & (chance <= 1)).all()


def test_two_runs_agree():
    parcels = some_parcels()
    assert (probabilities(fitted(parcels), parcels) == probabilities(fitted(parcels), parcels)).all()


def test_a_test_month_before_the_training_months_is_refused(tmp_path):
    path = tmp_path / "bad.toml"
    path.write_text('[data]\ntrain_months = ["2025-03"]\ntest_month = "2025-02"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="test month"):
        load_config(path)
