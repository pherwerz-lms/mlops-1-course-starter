"""Sends parcels to the service: uv run python send.py 2025-07-02

Plays the booking desk: every parcel of that day becomes one request to POST /predict.
"""

import json
import sys
import urllib.request

from parcels.data import read_parcels

URL = "http://localhost:8000/predict"


def main():
    day = sys.argv[1]
    parcels = read_parcels("data", [day[:7]])
    parcels = parcels[parcels["booked_at"].str.startswith(day)]
    versions = set()
    for parcel in parcels.to_dict("records"):
        request = urllib.request.Request(URL, json.dumps(parcel).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=10) as response:
            versions.add(json.load(response)["model_version"])
    print(f"{len(parcels)} requests sent, answered by version {', '.join(sorted(versions))}")


if __name__ == "__main__":
    main()
