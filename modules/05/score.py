"""The batch job: uv run python score.py 2025-07-01 for one day, or 2025-07 for a whole month."""

import sys
from pathlib import Path

from parcels.champion import load_champion
from parcels.data import read_parcels
from parcels.log import save


def main():
    when = sys.argv[1]
    if not Path("data", "parcels", f"{when[:7]}.csv").exists():
        sys.exit(f"There is no file for {when[:7]}.")
    parcels = read_parcels("data", [when[:7]])
    parcels = parcels[parcels["booked_at"].str.startswith(when)]
    champion = load_champion()
    if champion is None:
        sys.exit("There is no champion in the registry.")
    if parcels.empty:
        sys.exit(f"There are no parcels for {when}.")
    chance, late = champion.predict(parcels)
    count = save(parcels, chance, late, champion.version, "batch")
    print(f"{when}: {count} parcels, {int(late.sum())} predicted late, model version {champion.version}")


if __name__ == "__main__":
    main()
