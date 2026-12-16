"""Grades SQL exercise files without storing the answers.

Each check compares your query's result to *fingerprints* (hashes) of the correct
result: one for the whole result, one per row, plus the column names and row count.
That lets the checker tell you *what kind* of thing is off, and *which of your rows*
are off, without the answer sitting in the repo.
"""

import hashlib
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

import duckdb
import pytest

from lab import LEARNING_DB

TODO_MARKER = "-- YOUR QUERY BELOW"
ROW_CAP = 10_000  # no exercise returns anywhere near this; past it you almost certainly have a cross join


@dataclass
class Expected:
    columns: list[str]
    row_count: int
    digest: str
    ordered: bool = True
    decimals: int = 2
    # fingerprint of the right rows in any order (lets us say "wrong ORDER BY")
    unordered_digest: str | None = None
    # one fingerprint per expected row, so we can say *which* of your rows are off
    row_digests: list[str] = field(default_factory=list)
    # for single-row results: one fingerprint per column, so we can say *which column* is off
    cell_digests: list[str] = field(default_factory=list)
    # fingerprint of a common wrong answer (ordered or unordered) -> explanation of the likely mistake
    known_mistakes: dict[str, str] = field(default_factory=dict)
    # regex (case-insensitive) that must appear in your SQL -> what the task is making you practice
    must_mention: dict[str, str] = field(default_factory=dict)


def strip_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"--[^\n]*", "", sql)


def user_sql(path: Path) -> str:
    """The part of the exercise file below the marker (the learner's query)."""
    text = path.read_text(encoding="utf-8")
    return text.split(TODO_MARKER, 1)[1] if TODO_MARKER in text else text


def is_started(sql: str) -> bool:
    return bool(strip_comments(sql).strip().strip(";").strip())


def _user_sql(path: Path) -> str:
    body = user_sql(path)
    if not is_started(body):
        pytest.fail(f"Not started yet: write your query under '{TODO_MARKER}' in {path.name}", pytrace=False)
    return body


def run_sql(sql: str, cap: int = ROW_CAP) -> tuple[list[str], list[tuple]]:
    """Run SQL read-only against the learning DB. Returns (lower-cased column names, rows).

    Fetches at most cap+1 rows so a runaway query can't eat your memory.
    """
    if not LEARNING_DB.exists():
        pytest.fail("Learning database not found. Run `uv run lab setup-data` first.", pytrace=False)
    con = duckdb.connect(str(LEARNING_DB), read_only=True)
    try:
        rel = con.sql(sql)
        if rel is None:
            pytest.fail("Your file ran, but its last statement didn't return rows. End with a SELECT.", pytrace=False)
        rows = rel.limit(cap + 1).fetchall()
        if len(rows) > cap:
            pytest.fail(
                f"Your query returns more than {cap:,} rows. No exercise needs that many.\n"
                "Almost always this is a JOIN with a missing or wrong ON condition (a cross join: every row "
                "matched with every row). Check the join keys, then re-check the grain of each side.",
                pytrace=False,
            )
        return [c.lower() for c in rel.columns], rows
    except duckdb.Error as e:
        pytest.fail(f"DuckDB couldn't run your SQL:\n\n{e}\n\nRead the error from the top: it usually names the exact problem.", pytrace=False)
    finally:
        con.close()


def run_sql_file(path: Path) -> tuple[list[str], list[tuple]]:
    return run_sql(_user_sql(path))


def _norm(value, decimals: int) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, Decimal):
        value = float(value)
    if isinstance(value, float):
        rounded = round(value, decimals)
        if rounded == 0:
            return "0"
        if rounded.is_integer():
            return str(int(rounded))  # so 216.0 and 216 grade the same
        return f"{rounded:.{decimals}f}"
    return str(value)


def _line(row: tuple, decimals: int) -> str:
    return "|".join(_norm(v, decimals) for v in row)


def _digest(text: str, n: int = 16) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:n]


def fingerprint(rows: list[tuple], ordered: bool, decimals: int) -> str:
    lines = [_line(row, decimals) for row in rows]
    if not ordered:
        lines.sort()
    return _digest("\n".join(lines))


def row_fingerprints(rows: list[tuple], decimals: int) -> list[str]:
    return [_digest(_line(row, decimals), 12) for row in rows]


def cell_fingerprints(row: tuple, decimals: int) -> list[str]:
    return [_digest(_norm(v, decimals), 12) for v in row]


def _row_report(rows: list[tuple], expected: Expected) -> str:
    """Which of *your* rows match an expected row? Names only your rows, never the expected values."""
    if not expected.row_digests:
        return ""
    mine = row_fingerprints(rows, expected.decimals)
    wanted = set(expected.row_digests)
    matched = sum(1 for d in mine if d in wanted)
    bad_keys = [str(r[0]) for r, d in zip(rows, mine) if d not in wanted]
    if matched == 0 and rows:
        return (
            f"  0 of your {len(rows)} rows match an expected row. When *every* row is off, suspect something that "
            "touches all rows: a missing filter, the formula, NULL handling, or rounding. Not a few bad joins."
        )
    shown = ", ".join(bad_keys[:6]) + (" ..." if len(bad_keys) > 6 else "")
    return (
        f"  {matched} of your {len(rows)} rows match an expected row ({expected.row_count} expected).\n"
        f"  Rows of yours that don't match (by first column): {shown}\n"
        "  Pull just those with `lab sql` and compare them against the raw data by hand."
    )


def _cell_report(row: tuple, expected: Expected) -> str:
    if not expected.cell_digests or len(row) != len(expected.cell_digests):
        return ""
    mine = cell_fingerprints(row, expected.decimals)
    off = [c for c, a, b in zip(expected.columns, mine, expected.cell_digests) if a != b]
    ok = [c for c in expected.columns if c not in off]
    return f"  Columns that match: {', '.join(ok) or 'none'}.\n  Columns that differ: {', '.join(off)}."


def check_sql_exercise(path: Path, expected: Expected) -> None:
    sql = _user_sql(path)
    columns, rows = run_sql(sql)

    if columns != expected.columns:
        pytest.fail(
            "Column names (or their order) don't match.\n"
            f"  expected: {expected.columns}\n"
            f"  you have: {columns}\n"
            "Tip: name computed columns with AS, e.g. COUNT(*) AS plays.",
            pytrace=False,
        )

    digest = fingerprint(rows, expected.ordered, expected.decimals)
    unordered = fingerprint(rows, False, expected.decimals)
    correct = digest == expected.digest
    rows_right = correct or unordered == expected.unordered_digest

    clean = strip_comments(sql)
    for pattern, what in expected.must_mention.items():
        if not re.search(pattern, clean, flags=re.I):
            lead = "Right rows, but " if rows_right else "Before anything else: "
            pytest.fail(f"{lead}{what}", pytrace=False)

    if correct:
        return

    for d in (digest, unordered):
        if d in expected.known_mistakes:
            pytest.fail(f"Close! {expected.known_mistakes[d]}", pytrace=False)

    if len(rows) != expected.row_count:
        direction = "too many" if len(rows) > expected.row_count else "too few"
        pytest.fail(
            f"Expected {expected.row_count} rows, you returned {len(rows)} ({direction}).\n"
            "Re-read the task: check your filters (WHERE / HAVING), your GROUP BY grain, and any LIMIT.\n"
            + _row_report(rows, expected),
            pytrace=False,
        )

    if expected.ordered and unordered == expected.unordered_digest:
        pytest.fail(
            "Right rows, wrong order. Check your ORDER BY: column, direction, and the tie-breaker the task asks for.\n"
            "(Without a tie-breaker, tied rows come back in whatever order the engine feels like: not reproducible.\n"
            " And if you ORDER BY the un-rounded expression, ties in the rounded column break differently.)",
            pytrace=False,
        )

    detail = _cell_report(rows[0], expected) if len(rows) == 1 else _row_report(rows, expected)
    pytest.fail(
        "Columns and row count are right, but some values differ.\n"
        + (detail + "\n" if detail else "")
        + "Check: filters (regular season only?), NULL handling, the exact formula, and ROUND() digits.\n"
        "Stuck? `uv run lab hint <module> <exercise>` or ask Claude to review your query.",
        pytrace=False,
    )
