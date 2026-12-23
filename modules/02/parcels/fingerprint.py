"""Fingerprints: short texts that change when the content of a file changes."""

import hashlib
import json
from pathlib import Path


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def make_manifest(paths):
    """The name, size and hash of every file, and one fingerprint for all of them together."""
    files = [{"path": Path(path).as_posix(), "bytes": Path(path).stat().st_size, "sha256": file_hash(path)} for path in sorted(paths)]
    together = "\n".join(f"{one['sha256']}  {one['path']}" for one in files)
    return {"fingerprint": hashlib.sha256(together.encode()).hexdigest()[:12], "files": files}


def write_manifest(manifest, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def predictions_hash(chance):
    """One hash for a whole list of predictions, rounded to 6 places."""
    return hashlib.sha256(",".join(f"{one:.6f}" for one in chance).encode()).hexdigest()[:12]
