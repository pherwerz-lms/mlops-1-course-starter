"""Builds the model that the config file asks for."""

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from parcels.features import NUMBERS, WORDS

LATE_FROM = 0.5  # a parcel is called late from this probability on


def build_model(settings):
    prepare = ColumnTransformer([
        ("numbers", StandardScaler(), NUMBERS),
        ("words", OneHotEncoder(handle_unknown="ignore", sparse_output=False), WORDS),
    ])
    if settings["kind"] == "logistic":
        last = LogisticRegression(max_iter=1000, **settings["settings"])
    else:
        last = HistGradientBoostingClassifier(random_state=settings["seed"], early_stopping=False, **settings["settings"])
    return make_pipeline(prepare, last)
