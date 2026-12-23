"""Makes the folder of your project: uv run python project/start.py ~/my-loop

Run it in the course folder. It copies the finished programs of the course and the data of the northern branch into a
new folder, and makes a Git repository of it. It writes over nothing: the folder must be new or empty.
"""

import shutil
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
FILES = [".gitattributes", ".gitignore", "pyproject.toml", "uv.lock"]
KEEP = shutil.ignore_patterns("__pycache__", "monitor.toml", "gate.toml")


def main():
    if len(sys.argv) != 2:
        sys.exit("Name the new folder: uv run python project/start.py ~/my-loop")
    target = Path(sys.argv[1]).expanduser()
    if target.exists() and any(target.iterdir()):
        sys.exit(f"{target} is not empty. Name a new folder.")
    target.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        if not (COURSE / name).is_file():
            sys.exit(f"{name} is missing in the course folder. Run uv sync there first.")
        shutil.copy(COURSE / name, target / name)
    shutil.copytree(COURSE / "parcels", target / "parcels", ignore=KEEP)
    for folder in sorted((COURSE / "modules").iterdir()):
        shutil.copytree(folder, target, dirs_exist_ok=True, ignore=KEEP)
    shutil.copytree(COURSE / "project", target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "start.py", "README.md"))
    subprocess.run(["git", "init", "-q", "-b", "main", str(target)], check=True)
    print(f"{target} is ready. Two files are missing on purpose, and you write them: configs/gate.toml and configs/monitor.toml")


if __name__ == "__main__":
    main()
