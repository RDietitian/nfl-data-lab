"""Builds the small, frozen learning database used by the early SQL and Polars modules.

This is a snapshot of the 2024 season so that exercise answers never change under you.
From Module 03 on you'll build the *real* pipeline yourself, which pulls fresh data.

"Frozen" has a catch: nflverse re-publishes its files when it fixes stats, so a rebuild on
another day can differ from the snapshot the checks were fingerprinted against. That's why
`setup-data` records a manifest (row counts + a few sums per table) and `doctor` compares.
"""

import json

import duckdb
import nflreadpy as nfl

from lab import LEARNING_DB, LEARNING_MANIFEST

SEASON = 2024

# Cheap, DuckDB-version-independent probes that change whenever nflverse re-publishes a table.
PROBES = {
    "pbp": "SELECT COUNT(*), COUNT(DISTINCT game_id), ROUND(SUM(epa), 1) FROM pbp",
    "player_stats": "SELECT COUNT(*), SUM(passing_yards), SUM(receiving_yards), ROUND(SUM(fantasy_points_ppr), 1) FROM player_stats",
    "players": "SELECT COUNT(*), COUNT(DISTINCT gsis_id) FROM players",
    "schedules": "SELECT COUNT(*), SUM(total) FROM schedules",
    "draft_picks": "SELECT COUNT(*), MAX(season) FROM draft_picks",
}


def build_learning_db() -> None:
    LEARNING_DB.parent.mkdir(parents=True, exist_ok=True)
    tables = {
        "pbp": lambda: nfl.load_pbp([SEASON]),
        "player_stats": lambda: nfl.load_player_stats([SEASON]),
        "players": nfl.load_players,
        "schedules": lambda: nfl.load_schedules([SEASON]),
        "draft_picks": nfl.load_draft_picks,
    }
    tmp = LEARNING_DB.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    with duckdb.connect(str(tmp)) as con:
        for name, loader in tables.items():
            print(f"  downloading {name} ...", end="", flush=True)
            df = loader()  # a Polars DataFrame
            con.register("df_view", df)
            con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM df_view")
            con.unregister("df_view")
            print(f" {df.height:,} rows")
    LEARNING_DB.unlink(missing_ok=True)
    tmp.rename(LEARNING_DB)
    print(f"Learning database ready: {LEARNING_DB}")
    problems = verify_learning_db()
    if not LEARNING_MANIFEST.exists():
        write_manifest()
        print("Recorded the snapshot manifest (first build).")
    elif problems:
        print("\nWARNING: this build differs from the snapshot the checks were fingerprinted against:")
        for p in problems:
            print("  - " + p)
        print("nflverse probably re-published 2024 data. Ask Claude to re-fingerprint the checks, or keep going\n"
              "and treat a surprising FAIL with suspicion until that's done.")
    else:
        print("Matches the snapshot manifest. Checks will grade correctly.")


def snapshot() -> dict[str, list]:
    with duckdb.connect(str(LEARNING_DB), read_only=True) as con:
        return {name: _plain(con.sql(q).fetchall()[0]) for name, q in PROBES.items()}


def _plain(row) -> list:
    return [float(v) if hasattr(v, "is_integer") and not isinstance(v, int) else (int(v) if isinstance(v, int) else v) for v in row]


def write_manifest() -> None:
    LEARNING_MANIFEST.write_text(json.dumps({"season": SEASON, "tables": snapshot()}, indent=2), encoding="utf-8")


def verify_learning_db() -> list[str]:
    """Human-readable differences between the local DB and the manifest. Empty list = all good."""
    if not LEARNING_DB.exists():
        return ["learning database not built"]
    if not LEARNING_MANIFEST.exists():
        return []
    want = json.loads(LEARNING_MANIFEST.read_text(encoding="utf-8"))["tables"]
    have = snapshot()
    problems = []
    for name, expected in want.items():
        got = have.get(name)
        if got is None:
            problems.append(f"{name}: table missing")
        elif [round(x, 1) if isinstance(x, float) else x for x in got] != [round(x, 1) if isinstance(x, float) else x for x in expected]:
            problems.append(f"{name}: expected {expected}, found {got}")
    return problems
