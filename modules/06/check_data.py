"""Checks every month of the data folder: uv run python check_data.py"""

import sys
from pathlib import Path

from parcels.checks import check_parcels
from parcels.data import read_parcels


def main():
    faults = 0
    months = sorted(path.stem for path in Path("data/parcels").glob("*.csv"))
    for month in months:
        for fault in check_parcels(read_parcels("data", [month]), least=1000):
            faults += 1
            print(f"{month}: {fault}")
    print(f"{len(months)} months checked, {faults} faults")
    return bool(faults)


if __name__ == "__main__":
    sys.exit(main())
