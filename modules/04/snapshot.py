"""Writes down which data files there are, and refuses a file that was edited afterwards.

    uv run python snapshot.py            adds new files to data/manifest.json
    uv run python snapshot.py --check    only looks
"""

import json
import sys
from pathlib import Path

from parcels.fingerprint import make_manifest, write_manifest

MANIFEST = Path("data/manifest.json")


def main():
    now = make_manifest([*Path("data").glob("*/*.csv")])
    known = {one["path"]: one["sha256"] for one in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]} if MANIFEST.exists() else {}
    here = {one["path"]: one["sha256"] for one in now["files"]}
    edited = [path for path in known if path in here and here[path] != known[path]]
    missing = [path for path in known if path not in here]
    new = [path for path in here if path not in known]
    if edited or missing:
        print("EDITED:", ", ".join(edited) or "none", "| MISSING:", ", ".join(missing) or "none")
        return 1
    if "--check" in sys.argv:
        print(f"{len(here)} files, {len(new)} not in the manifest")
        return bool(new)
    write_manifest(now, MANIFEST)
    print(f"{len(here)} files in the manifest, {len(new)} of them new, fingerprint {now['fingerprint']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
