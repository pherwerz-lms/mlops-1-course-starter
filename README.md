# MLOps 1: From model to production

The course files. You clone this repository once and work in it for the whole course. The lessons tell you when to use what.

```bash
git clone https://github.com/pherwerz-lms/mlops-1-course-starter.git ~/parcels
cd ~/parcels
uv sync
uv run python check_tools.py
```

You need Git, [uv](https://docs.astral.sh/uv/) 0.14 or later, Docker with Compose, curl, 8 GB of memory and about 6 GB of free disk. On Windows, work in WSL 2.

| Here | What it is |
| --- | --- |
| `data/` | parcels and outcomes of 2025, one file a month, 36,000 parcels |
| `parcels/` | the Python package. It grows with the course |
| `modules/` | the files that each module brings |
| `begin.py` | `uv run python begin.py 4` puts the files of module 4 into place and builds the state in which it begins |
| `check_tools.py` | says whether your computer is ready |
| `project/` | what you need for the project |

Harmattan Couriers, its people and its parcels are invented. The data were made by a program with a fixed seed.

## Licence

The code and the invented data in this repository are under the MIT licence: see `LICENSE`. You may copy, change and publish them, as long as the notice stays.
