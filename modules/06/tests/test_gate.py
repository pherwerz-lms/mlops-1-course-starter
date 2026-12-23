"""Tests for the gate and the data checks."""

import pandas as pd

from parcels.checks import COLUMNS, check_parcels
from parcels.gate import check_challenger, check_floors

RULES = {"floors": {"auc": 0.70, "city_accuracy": 0.65}, "challenger": {"margin": 0.005, "city_drop": 0.02}}
CHAMPION = {"auc": 0.80, "accuracy": 0.75, "accuracy_Lagos": 0.74, "accuracy_Abuja": 0.76}


def test_a_better_challenger_passes():
    assert check_challenger({**CHAMPION, "auc": 0.82}, CHAMPION, RULES) == []


def test_the_same_model_again_does_not_pass():
    assert len(check_challenger(dict(CHAMPION), CHAMPION, RULES)) == 1


def test_one_weak_city_is_enough_to_stop_a_release():
    reasons = check_challenger({**CHAMPION, "auc": 0.90, "accuracy_Abuja": 0.70}, CHAMPION, RULES)
    assert reasons == ["accuracy_Abuja falls from 0.760 to 0.700"]


def test_a_weak_model_does_not_reach_the_floor():
    assert len(check_floors({**CHAMPION, "auc": 0.60}, RULES)) == 1


def test_a_missing_column_is_named():
    parcels = pd.DataFrame(columns=[name for name in COLUMNS if name != "weight_kg"])
    assert check_parcels(parcels) == ["missing column: weight_kg"]
