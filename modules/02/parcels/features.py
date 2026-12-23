"""The one place where a parcel becomes the columns of the model. Training and serving both use it."""

import pandas as pd

NUMBERS = ["distance_km", "weight_kg", "depot_queue", "hour", "weekday"]
WORDS = ["city", "service", "vehicle"]


def make_features(parcels):
    booked = pd.to_datetime(parcels["booked_at"])
    features = pd.DataFrame(index=parcels.index)
    for name in ("distance_km", "weight_kg", "depot_queue"):
        features[name] = parcels[name].astype(float)
    features["hour"] = booked.dt.hour.astype(float)
    features["weekday"] = booked.dt.day_of_week.astype(float)
    features["city"] = parcels["city"].str.strip().str.title()
    features["service"] = parcels["service"].str.strip().str.lower()
    features["vehicle"] = parcels["vehicle"].str.strip().str.lower()
    return features[NUMBERS + WORDS]
