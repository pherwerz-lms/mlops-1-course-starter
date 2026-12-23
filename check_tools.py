"""Checks that the tools of the course are ready: uv run python check_tools.py"""

import hashlib
import platform
import shutil
import subprocess
from importlib.metadata import version
from pathlib import Path

PACKAGES = ["mlflow", "scikit-learn", "pandas", "numpy", "fastapi", "evidently", "pytest"]


def main():
    faults = []
    print("python", ".".join(platform.python_version_tuple()[:2]))
    for name in PACKAGES:
        print(name, version(name))
    for command in (["git", "--version"], ["docker", "info"], ["docker", "compose", "version"]):
        found = shutil.which(command[0]) and subprocess.run(command, capture_output=True).returncode == 0
        print(" ".join(command[:2]), "works" if found else "DOES NOT WORK")
        if not found:
            faults.append(" ".join(command))
    parcels = 0
    for line in Path("data/SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ")
        content = Path("data", name).read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            faults.append(f"data/{name} is not the file of the course")
        if name.startswith("parcels/"):
            parcels += content.count(b"\n") - 1
    print("parcels", parcels)
    print("ready for the course" if not faults else "NOT READY: " + "; ".join(faults))


if __name__ == "__main__":
    main()
