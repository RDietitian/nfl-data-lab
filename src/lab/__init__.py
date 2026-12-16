"""Lab tooling: progress tracking, hints, spaced review, data setup and exercise checks.

You don't need to edit anything in here. Your work goes in `modules/` and `src/nfl_pipeline/`.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULES_DIR = ROOT / "modules"
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"
LEARNING_DB = DATA_DIR / "learning" / "nfl.duckdb"
STATE_FILE = ROOT / ".lab" / "state.json"
# What the learning DB looked like when the checks were fingerprinted. Lives in the repo on purpose.
LEARNING_MANIFEST = Path(__file__).parent / "learning_manifest.json"
