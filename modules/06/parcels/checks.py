"""Rules for the data and for the behaviour of a model. Each check returns a list of what is wrong."""

from parcels.evaluate import probabilities

COLUMNS = ["parcel_id", "booked_at", "city", "service", "vehicle", "distance_km", "weight_kg", "depot_queue"]
RANGES = {"distance_km": (0.1, 2000), "weight_kg": (0.1, 200), "depot_queue": (0, 1000)}
WORDS = {"service": {"standard", "express"}, "vehicle": {"bike", "van", "truck"}}


def check_parcels(parcels, least=1):
    """The rules that a table of parcels breaks. An empty list means that it may be used."""
    missing = [name for name in COLUMNS if name not in parcels.columns]
    if missing:
        return [f"missing column: {name}" for name in missing]
    broken = []
    if len(parcels) < least:
        broken.append(f"only {len(parcels)} rows, at least {least} expected")
    if parcels["parcel_id"].duplicated().any():
        broken.append(f"{int(parcels['parcel_id'].duplicated().sum())} parcel ids stand there twice")
    for name in COLUMNS:
        if parcels[name].isna().any():
            broken.append(f"{name}: {int(parcels[name].isna().sum())} values are missing")
    for name, (low, high) in RANGES.items():
        outside = int(((parcels[name] < low) | (parcels[name] > high)).sum())
        if outside:
            broken.append(f"{name}: {outside} values outside {low} to {high}")
    for name, allowed in WORDS.items():
        strange = sorted(set(parcels[name].dropna()) - allowed)
        if strange:
            broken.append(f"{name}: unknown value {', '.join(strange)}")
    return broken


def check_behaviour(model, parcels):
    """One change that must not matter, and one that must."""
    broken, before = [], probabilities(model, parcels)
    shouted = parcels.assign(city=parcels["city"].str.upper() + " ")
    if (probabilities(model, shouted) != before).any():
        broken.append("the way a city is written changes the prediction")
    queue = parcels.assign(depot_queue=parcels["depot_queue"] + 30)
    if probabilities(model, queue).mean() < before.mean() + 0.02:
        broken.append("a longer queue at the depot does not make parcels later")
    return broken
