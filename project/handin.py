"""Puts what the course page needs into the folder handin/: uv run python handin.py

The page takes at most 20 files. It does not take files without an ending, files that begin with a dot, or uv.lock. So
this program copies them under other names, and joins your Python files. It takes only files that Git knows. Commit first.
"""

import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

TWINS = {
    "README.md": "README.md",
    "pyproject.toml": "pyproject.toml",
    "compose.yaml": "compose.yaml",
    "Dockerfile": "Dockerfile.txt",
    "data/manifest.json": "manifest.json",
    "docs/runbook.md": "runbook.md",
    "docs/model-card.md": "model-card.md",
}
EVIDENCE = ["train", "serve", "gate", "watch", "retrain", "rollback"]
OUT = Path("handin")


def git(*words):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *words], capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        sys.exit("Git says: " + done.stderr.strip())
    return done.stdout.splitlines()


def join(names):
    """Each file begins with a line that says its name."""
    return "\n".join(f"#### FILE {name}\n{Path(name).read_text(encoding='utf-8').rstrip()}\n" for name in names)


def main():
    if not Path("pyproject.toml").is_file():
        sys.exit("Run this in the main folder of your project, where pyproject.toml is.")
    known = [name for name in git("ls-files") if not name.startswith("handin/") and Path(name).is_file()]
    changes = [line for line in git("status", "--porcelain") if "handin" not in line]
    if changes:
        print("Not committed yet, so perhaps not in the hand-in:", *changes, sep="\n  ")

    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "evidence").mkdir(parents=True)
    texts, missing = {"files.txt": "\n".join(known) + "\n"}, []
    wanted = {**TWINS, **{f"evidence/{name}.txt": f"evidence/{name}.txt" for name in EVIDENCE}}
    for name, twin in wanted.items():
        if name in known:
            texts[twin] = Path(name).read_text(encoding="utf-8")
        else:
            missing.append(name)
    if "uv.lock" in known:
        packages = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))["package"]
        texts["uv-lock.txt"] = "".join(f"{one['name']}=={one.get('version', '')}\n" for one in packages)
    else:
        missing.append("uv.lock")

    code = [name for name in known if name.endswith(".py") and name not in ("handin.py", "record.py")]
    parts = {
        "workflow.txt": [name for name in known if name.startswith(".github/workflows/") and name.endswith((".yml", ".yaml"))],
        "configs.txt": [name for name in known if name.startswith("configs/") and name.endswith(".toml")],
        "code-tests.txt": [name for name in code if name.startswith("tests/")],
        "code-app.txt": [name for name in code if not name.startswith("tests/")],
    }
    for twin, names in parts.items():
        if names:
            texts[twin] = join(names)
        else:
            missing.append(f"files for {twin}")

    for name, text in texts.items():
        (OUT / name).write_text(text, encoding="utf-8")
    size = sum(len(text) for text in texts.values())
    print(f"{len(texts)} files with {size} characters are in {OUT}/")
    if size > 300_000 or any(len(text.encode()) > 200_000 for text in texts.values()):
        print("That is too much for the page: 300,000 characters in all, and 200,000 bytes for one file.")
    if missing:
        print("Missing, or not known to Git:", *missing, sep="\n  ")


if __name__ == "__main__":
    main()
