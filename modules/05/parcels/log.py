"""The prediction log: one row for each parcel, day and model version, in a SQLite file."""

import datetime as dt
import json
import os
import sqlite3
from contextlib import closing

TABLE = """
CREATE TABLE IF NOT EXISTS predictions (
    parcel_id     TEXT NOT NULL,
    day           TEXT NOT NULL,
    model_version TEXT NOT NULL,
    made_at       TEXT NOT NULL,
    source        TEXT NOT NULL,
    chance        REAL NOT NULL,
    late          INTEGER NOT NULL,
    inputs        TEXT NOT NULL,
    PRIMARY KEY (parcel_id, day, model_version)
)
"""
SAVE = """
INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT (parcel_id, day, model_version) DO UPDATE SET
    made_at = excluded.made_at, source = excluded.source, chance = excluded.chance, late = excluded.late, inputs = excluded.inputs
"""


def open_log(path=None):
    connection = sqlite3.connect(path or os.environ.get("PREDICTION_LOG", "predictions.db"))
    connection.execute(TABLE)
    return connection


def save(parcels, chance, late, version, source, path=None):
    """parcels: a table with parcel_id, booked_at and the inputs. A row that is there already is written over."""
    now = dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    rows = []
    for parcel, one, flag in zip(parcels.to_dict("records"), chance, late):
        inputs = {name: value for name, value in parcel.items() if name != "parcel_id"}
        rows.append((parcel["parcel_id"], parcel["booked_at"][:10], str(version), now, source, round(float(one), 6), int(flag), json.dumps(inputs)))
    with closing(open_log(path)) as connection, connection:
        connection.executemany(SAVE, rows)
    return len(rows)
