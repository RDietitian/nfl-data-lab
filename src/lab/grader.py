"""One place that knows how to grade an exercise, used by the CLI, the app, and pytest.

The checks themselves live in `modules/NN/checks/test_*.py` as pytest tests (so `uv run pytest`
works too, which is how you'd run tests on a real project). This module imports the EXPECTED
table from that file and runs the same check in-process, catching the failure message.
"""

import importlib.util
from dataclasses import dataclass
from pathlib import Path

import duckdb
import polars as pl
import pytest

from lab import LEARNING_DB
from lab.sqlcheck import TODO_MARKER, Expected, check_sql_exercise, is_started, strip_comments, user_sql


@dataclass
class GradeResult:
    exercise: str
    ok: bool
    message: str
    rows: int | None = None  # rows the attempt returned, when it ran


def load_expected(module: Path) -> dict[str, Expected]:
    checks = sorted((module / "checks").glob("test_*.py")) if (module / "checks").exists() else []
    expected: dict[str, Expected] = {}
    for path in checks:
        spec = importlib.util.spec_from_file_location(f"checks_{module.name}_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        expected.update(getattr(mod, "EXPECTED", {}))
    return expected


def exercise_path(module: Path, exercise: str) -> Path:
    return module / "exercises" / f"{exercise}.sql"


def task_text(module: Path, exercise: str) -> str:
    """The task description: everything above the marker, with the comment dashes removed."""
    path = exercise_path(module, exercise)
    if not path.exists():
        return ""
    head = path.read_text(encoding="utf-8").split(TODO_MARKER, 1)[0]
    lines = [line[2:].strip() if line.startswith("--") else line.rstrip() for line in head.splitlines()]
    return "\n".join(lines).strip()


def read_attempt(module: Path, exercise: str) -> str:
    path = exercise_path(module, exercise)
    return user_sql(path).strip("\n") if path.exists() else ""


def write_attempt(module: Path, exercise: str, sql: str) -> None:
    """Replace everything under the marker with sql, keeping the task header intact."""
    path = exercise_path(module, exercise)
    head = path.read_text(encoding="utf-8").split(TODO_MARKER, 1)[0]
    path.write_text(f"{head}{TODO_MARKER}\n{sql.strip()}\n", encoding="utf-8")


def attempt_started(module: Path, exercise: str) -> bool:
    return is_started(read_attempt(module, exercise))


def grade(module: Path, exercise: str) -> GradeResult:
    expected = load_expected(module)
    if exercise not in expected:
        known = ", ".join(expected) or "none"
        return GradeResult(exercise, False, f"No check named {exercise} in {module.name}. Exercises: {known}.")
    path = exercise_path(module, exercise)
    if not path.exists():
        return GradeResult(exercise, False, f"Exercise file missing: {path.relative_to(module.parent.parent)}")
    try:
        check_sql_exercise(path, expected[exercise])
    except pytest.fail.Exception as failure:
        return GradeResult(exercise, False, str(failure.msg or failure), rows=_row_count_in(str(failure.msg or "")))
    return GradeResult(exercise, True, "Fingerprint matches.", rows=expected[exercise].row_count)


def _row_count_in(message: str) -> int | None:
    import re

    m = re.search(r"you returned (\d+)", message)
    return int(m.group(1)) if m else None


def preview(sql: str, limit: int = 20, cap: int = 100_000) -> tuple[pl.DataFrame, int, bool]:
    """Run ad-hoc SQL read-only. Returns (first `limit` rows as a DataFrame, row count, count_was_capped)."""
    if not LEARNING_DB.exists():
        raise FileNotFoundError("Learning database not found. Run `uv run lab setup-data` first.")
    sql = strip_comments(sql).strip().rstrip(";").strip()
    if not sql:
        raise ValueError("Nothing to run yet.")
    with duckdb.connect(str(LEARNING_DB), read_only=True) as con:
        rel = con.sql(sql)
        if rel is None:
            return pl.DataFrame(), 0, False
        df = rel.limit(limit).pl()
        n = len(rel.limit(cap + 1).fetchall())
        return df, min(n, cap), n > cap
