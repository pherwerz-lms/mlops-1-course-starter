"""Runs a command, shows what it prints, and writes both into a file, with the time.

    uv run python record.py retrain uv run python retrain.py --last 2025-09 --holdout 2025-10
    uv run python record.py serve "curl -s -i http://localhost:8000/health"

The first word is the name of the file: here evidence/retrain.txt. Each call adds to the end of the file.
"""

import datetime as dt
import shlex
import subprocess
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        sys.exit("Name the file and the command: uv run python record.py train uv run python train.py")
    path = Path("evidence", f"{sys.argv[1]}.txt")
    words = sys.argv[2:]
    command = words[0] if len(words) == 1 else shlex.join(words)
    path.parent.mkdir(exist_ok=True)
    begin = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    done = subprocess.run(["bash", "-c", command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    print(done.stdout.rstrip())
    with open(path, "a", encoding="utf-8") as file:
        file.write(f"### {begin} $ {command}\n{done.stdout.rstrip()}\n### exit code {done.returncode}\n\n")
    return done.returncode


if __name__ == "__main__":
    sys.exit(main())
