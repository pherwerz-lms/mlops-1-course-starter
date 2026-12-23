"""Begins a module: uv run python begin.py 4

Copies the files of modules 2 to 4 into this folder, and then builds the state in which module 4 begins: the runs
and versions of MLflow, and the prediction log. So everybody begins a module in the same way, also after a mistake.
What was there before goes into kept/, and nothing is deleted. Stop the tracking server first.
"""

import datetime as dt
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

LAST = 9
STATE = ["mlflow.db", "mlflow.db-shm", "mlflow.db-wal", "mlartifacts", "mlruns", "predictions.db", "model", "out"]
SETUP = {
    4: ["train.py configs/train.toml", "train.py configs/boosting.toml"],
    5: ["train.py configs/train.toml --register", "train.py configs/boosting.toml --register", "release.py promote 1 --by course", "release.py promote 2 --by course"],
    6: ["snapshot.py"],
    7: ["train.py configs/deeper.toml --register"],
    8: [f"score.py 2025-{month:02}" for month in range(7, 12)],
    9: ["retrain.py --last 2025-10 --holdout 2025-11", "release.py promote 4 --month 2025-11 --by course"],
}


def run(command):
    env = {**os.environ, "MLFLOW_TRACKING_URI": "sqlite:///mlflow.db", "PYTHONWARNINGS": "ignore"}
    done = subprocess.run([sys.executable, *command.split()], env=env, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{command} failed:\n{done.stdout}{done.stderr}")


def main():
    number = int(sys.argv[1])
    if not 2 <= number <= LAST:
        sys.exit("Name a module from 2 to 9.")
    with socket.socket() as door:
        door.settimeout(1)
        if door.connect_ex(("127.0.0.1", 5000)) == 0:
            sys.exit("Something answers at port 5000. Stop the tracking server with Ctrl+C (or docker compose down), and try again.")

    kept = Path("kept", dt.datetime.now().strftime("%Y-%m-%d-%H%M%S"))
    for folder in sorted(Path("modules").iterdir()):
        if int(folder.name) > number:
            continue
        for source in sorted(path for path in folder.rglob("*") if path.is_file()):
            target = source.relative_to(folder)
            newest = max((one for one in Path("modules").iterdir() if int(one.name) <= number and (one / target).is_file()), key=lambda one: one.name)
            if newest != folder or (target.is_file() and target.read_bytes() == source.read_bytes()):
                continue
            if target.is_file():
                (kept / target).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(target, kept / target)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source, target)
    print(f"files: module {number}")

    for name in STATE:
        if Path(name).exists():
            kept.mkdir(parents=True, exist_ok=True)
            shutil.move(name, kept / name)
    for module, commands in SETUP.items():
        if module <= number and not (number > 4 and module == 4):
            for command in commands:
                print("  ", command, flush=True)
                run(command)
    if kept.exists():
        print("what was here before is in", kept.as_posix())
    print(f"ready for module {number}")


if __name__ == "__main__":
    main()
