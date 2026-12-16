"""NFL Data Lab progress app. Run with `uv run lab app` (or `uv run lab app --phone`).

Same state as the CLI (`.lab/state.json`), with a UI: dashboard, exercise workbench, spaced review,
notes, SQL scratchpad, career ladder, docs. Laid out to work on a phone.
"""

import re
import tomllib
from datetime import date
from pathlib import Path

import streamlit as st

from lab import DOCS_DIR, LEARNING_DB, ROOT, grader, progress

SKILLS_FILE = Path(__file__).with_name("skills.toml")

st.set_page_config(page_title="NFL Data Lab", page_icon="🏈", layout="centered", initial_sidebar_state="collapsed")


# ---------------------------------------------------------------- helpers

def _md(text: str) -> str:
    """Make plain multi-line text render with line breaks in Streamlit's markdown."""
    return text.strip().replace("\n", "  \n")


def _module_label(module: Path, state: dict) -> str:
    exercises = progress.exercises_for(module)
    if not exercises:
        return f"{module.name}  {'✅' if module.name in state['manual_done'] else '▫️'}"
    done = sum(1 for e in exercises if e in progress.passed_exercises(module, state))
    return f"{module.name}  {done}/{len(exercises)}" + ("  ✅" if done == len(exercises) else "")


def _readme_section(module: Path, heading_startswith: str) -> str:
    text = (module / "README.md").read_text(encoding="utf-8") if (module / "README.md").exists() else ""
    lines, keep, out = text.splitlines(), False, []
    for line in lines:
        if line.startswith("## "):
            keep = line[3:].strip().lower().startswith(heading_startswith.lower())
            continue
        if keep:
            out.append(line)
    return "\n".join(out).strip()


def _data_warnings() -> None:
    if not LEARNING_DB.exists():
        st.warning("Learning database not built yet. In a terminal: `uv run lab setup-data`")
        return
    from lab.data import verify_learning_db
    problems = verify_learning_db()
    if problems:
        st.warning("Your learning database differs from the snapshot the checks were built on. "
                   "Checks may fail for reasons that aren't yours. Run `uv run lab doctor`.")


def _current_module(state: dict) -> Path | None:
    for module in progress.list_modules():
        if not progress.is_module_done(module, state):
            return module
    return None


# ---------------------------------------------------------------- pages

def page_dashboard() -> None:
    state = progress.load_state()
    st.title("🏈 NFL Data Lab")
    _data_warnings()

    modules = progress.list_modules()
    done_modules = sum(1 for m in modules if progress.is_module_done(m, state))
    passed = sum(len(v) for v in state["passed"].values())
    total_ex = sum(len(progress.exercises_for(m)) for m in modules)
    review = progress.review_summary(state)
    hits, total = progress.calibration(state)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Modules", f"{done_modules}/{len(modules)}")
    c2.metric("Exercises", f"{passed}/{total_ex}")
    c3.metric("Cards due", review["due"], help="Spaced-review cards due today. Ten minutes. Do them first.")
    c4.metric("Calibration", f"{hits}/{total}" if total else "–", help="Row-count predictions that matched.")

    if review["due"]:
        st.info(f"**{review['due']} review card(s) due.** Retrieval first, module work second. → Review page")

    st.subheader("Modules")
    for module in modules:
        exercises = progress.exercises_for(module)
        with st.container(border=True):
            if not exercises:
                done = module.name in state["manual_done"]
                st.markdown(f"**{module.name}**  {'✅ complete' if done else 'manual module: follow its README, then mark complete on the Module page'}")
                continue
            got = progress.passed_exercises(module, state)
            n = sum(1 for e in exercises if e in got)
            hints = sum(progress.hints_used(module, e, state) for e in exercises)
            st.markdown(f"**{module.name}**  {n}/{len(exercises)}" + ("  ✅" if n == len(exercises) else "")
                        + (f"  ·  {hints} hint{'s' if hints != 1 else ''} used" if hints else ""))
            st.progress(n / len(exercises))
            st.caption("  ".join(("✅ " if e in got else "▫️ ") + e for e in exercises))

    nxt = _current_module(state)
    if nxt is not None:
        st.subheader("Next")
        st.markdown(f"Open **{nxt.name}** on the Module page. " + ("Follow its README and mark it complete." if not progress.exercises_for(nxt) else "Grain first, prediction second, query third."))
    else:
        st.success("Every available module is done. Ask Claude to generate the next one.")

    if state["activity"]:
        with st.expander("Recent activity"):
            for ev in reversed(state["activity"][-12:]):
                st.caption(f"{ev['at'][:16].replace('T', ' ')}  {ev['event']}")


def page_module() -> None:
    state = progress.load_state()
    modules = progress.list_modules()
    if not modules:
        st.info("No modules yet.")
        return
    current = _current_module(state) or modules[-1]
    labels = {m.name: _module_label(m, state) for m in modules}
    chosen = st.selectbox("Module", [m.name for m in modules], index=[m.name for m in modules].index(current.name),
                          format_func=lambda n: labels[n])
    module = next(m for m in modules if m.name == chosen)
    st.title(module.name.replace("_", " ").title())
    _data_warnings()

    readme = module / "README.md"
    with st.expander("📖 Lesson (README)", expanded=False):
        st.markdown(readme.read_text(encoding="utf-8") if readme.exists() else "_No README yet._")

    exercises = progress.exercises_for(module)
    if not exercises:
        done = module.name in state["manual_done"]
        if done:
            st.success("Marked complete.")
        elif st.button("Mark this module complete", type="primary", use_container_width=True):
            progress.mark_manual_done(module)
            st.rerun()
        return

    got = progress.passed_exercises(module, state)
    first_open = next((e for e in exercises if e not in got), exercises[0])
    ex = st.radio("Exercise", exercises, index=exercises.index(first_open), horizontal=True,
                  format_func=lambda e: ("✅ " if e in got else "") + e)

    st.markdown("#### Task")
    st.code(grader.task_text(module, ex), language="text")

    key = f"sql::{module.name}::{ex}"
    if key not in st.session_state:
        st.session_state[key] = grader.read_attempt(module, ex)

    st.markdown("#### Before you write: grain and prediction")
    pcol1, pcol2 = st.columns([2, 1])
    grain = pcol1.text_input("One row of the result = one …", key=f"grain::{key}", placeholder="e.g. team, for the regular season")
    predicted = pcol2.number_input("Rows you expect", min_value=0, step=1, value=None, key=f"rows::{key}", placeholder="?")

    st.markdown("#### Your query")
    st.text_area("SQL", key=key, height=240, label_visibility="collapsed",
                 placeholder="-- write your query here; it's saved into the exercise file when you Run or Check")
    b1, b2, b3, b4 = st.columns(4)
    run = b1.button("▶ Run", use_container_width=True)
    check = b2.button("✔ Check", type="primary", use_container_width=True)
    if b3.button("↻ Reload file", use_container_width=True, help="Pick up edits you made in VS Code"):
        st.session_state[key] = grader.read_attempt(module, ex)
        st.rerun()
    unlock = b4.button("💡 Hint", use_container_width=True, help="Unlock the next tier (one at a time)")

    sql = st.session_state[key]
    if run or check:
        grader.write_attempt(module, ex, sql)
    if run:
        try:
            df, n, capped = grader.preview(sql, limit=50)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"{n:,}{'+' if capped else ''} row(s)" + (", showing 50" if n > 50 else ""))
            if predicted is not None and predicted != n and not capped:
                st.warning(f"You predicted {int(predicted)} rows, this returns {n:,}. Say why before you change anything.")
        except Exception as e:  # noqa: BLE001 — show DuckDB's message as teaching text
            st.error(_md(f"DuckDB couldn't run that:\n\n{e}\n\nRead the error from the top: it usually names the exact problem."))
    if check:
        result = grader.grade(module, ex)
        if predicted is not None:
            progress.record_prediction(module, ex, int(predicted), result.rows, result.ok)
        if result.ok:
            progress.mark_passed(module, ex)
            st.success(_md(f"PASS  {ex}\n\n{result.message}\n\nNow, without looking: what is the grain, and what would break this query?"))
            if predicted is not None and result.rows is not None:
                st.caption("Prediction matched." if int(predicted) == result.rows else f"You predicted {int(predicted)} rows; it returns {result.rows}. Worth a sentence in NOTES.md.")
            st.balloons()
        else:
            st.error(_md(f"FAIL  {ex}\n\n{result.message}"))
            if predicted is not None and result.rows is not None and int(predicted) != result.rows:
                st.caption(f"You predicted {int(predicted)} rows and got {result.rows}. Explain the gap to yourself first.")
    if unlock:
        tier, total, text = progress.next_hint(module, ex)
        if text is None:
            st.info(f"You've seen all {total} hints. Next step: ask Claude for a review of your attempt (not the answer).")
        else:
            st.rerun()

    unlocked = progress.unlocked_hints(module, ex)
    if unlocked:
        with st.expander(f"💡 Hints unlocked ({len(unlocked)}/{len(progress.load_hints(module).get(ex, []))})", expanded=True):
            for i, text in enumerate(unlocked, 1):
                st.markdown(f"**Hint {i}.** {text}")

    with st.expander("Reflection questions for this module"):
        st.markdown(_readme_section(module, "Reflection") or "_See the README._")
        st.caption("Write your answers on the Notes page.")


def page_review() -> None:
    st.title("🔁 Review")
    state = progress.load_state()
    summary = progress.review_summary(state)
    c1, c2, c3 = st.columns(3)
    c1.metric("Due today", summary["due"])
    c2.metric("New", summary["new"])
    c3.metric("Mastered", f"{summary['mastered']}/{summary['active']}", help="Cards in box 4 or 5 (14- and 30-day intervals).")

    again = st.session_state.setdefault("review_again", set())
    due = progress.due_cards(state=state)
    due.sort(key=lambda c: c["key"] in again)  # cards you missed this session go to the back
    if not due:
        st.success("Nothing due. Spacing is doing its job: come back tomorrow, or start the next module to add cards.")
        upcoming = sorted((e["due"], k) for k, e in state["review"].items())
        if upcoming:
            st.caption(f"Next card due {upcoming[0][0]}.")
        return

    card = due[0]
    st.caption(f"{len(due)} left today  ·  {card['module']}  ·  {card['kind']}  ·  box {card['box']}")
    with st.container(border=True):
        st.markdown(f"### {card['prompt']}")
        if card["kind"] == "write":
            st.caption("Write it in the SQL page (or on paper), run it, check the row count. Then reveal.")
    revealed = st.session_state.get("revealed") == card["key"]
    if not revealed:
        st.markdown("_Answer out loud or on paper first. Recognition feels like knowing; retrieval is knowing._")
        if st.button("Reveal", type="primary", use_container_width=True):
            st.session_state["revealed"] = card["key"]
            st.rerun()
        return
    with st.container(border=True):
        st.markdown(card["answer"] or "_No stored answer: check yourself with `lab sql` or the README._")
    st.markdown("How did it go?")
    r1, r2, r3, r4 = st.columns(4)
    choice = None
    if r1.button("Again", use_container_width=True):
        choice = "again"
    if r2.button("Hard", use_container_width=True):
        choice = "hard"
    if r3.button("Good", type="primary", use_container_width=True):
        choice = "good"
    if r4.button("Easy", use_container_width=True):
        choice = "easy"
    if choice:
        progress.rate_card(card["key"], choice)
        if choice == "again":
            again.add(card["key"])
        st.session_state.pop("revealed", None)
        st.rerun()


def page_notes() -> None:
    st.title("📝 Notes")
    state = progress.load_state()
    modules = progress.list_modules()
    current = _current_module(state) or modules[-1]
    chosen = st.selectbox("Module", [m.name for m in modules], index=[m.name for m in modules].index(current.name))
    module = next(m for m in modules if m.name == chosen)
    with st.expander("Reflection questions", expanded=True):
        st.markdown(_readme_section(module, "Reflection") or "_See the README._")
    notes_path = module / "NOTES.md"
    key = f"notes::{module.name}"
    if key not in st.session_state:
        st.session_state[key] = notes_path.read_text(encoding="utf-8") if notes_path.exists() else (
            f"# {module.name} — notes\n\n## Reflection\n\n## Mistakes I made (and the category: grain / filter / NULL / ordering)\n\n"
            "## Two interview questions I can now answer\n\n## Show it at work this week\n\n## If AI helped: what I verified\n"
        )
    st.text_area("NOTES.md (saved into the module folder, committed with your work)", key=key, height=420)
    if st.button("Save notes", type="primary", use_container_width=True):
        notes_path.write_text(st.session_state[key], encoding="utf-8")
        st.success(f"Saved {notes_path.relative_to(ROOT)}")


def page_sql() -> None:
    st.title("🗄️ SQL scratchpad")
    _data_warnings()
    if not LEARNING_DB.exists():
        return
    with st.expander("Tables and columns"):
        try:
            tables, _, _ = grader.preview("SELECT table_name FROM information_schema.tables ORDER BY 1", limit=50)
            names = tables.get_column("table_name").to_list()
            t = st.selectbox("Table", names)
            cols, _, _ = grader.preview(f"DESCRIBE {t}", limit=400)
            st.dataframe(cols.select(["column_name", "column_type"]), use_container_width=True, hide_index=True, height=300)
        except Exception as e:  # noqa: BLE001
            st.caption(str(e))
    sql = st.text_area("Query", key="scratch_sql", height=180, placeholder="SELECT posteam, COUNT(*) AS plays FROM pbp GROUP BY 1 ORDER BY 2 DESC")
    limit = st.slider("Rows to show", 10, 200, 50)
    if st.button("▶ Run", type="primary", use_container_width=True) and sql.strip():
        try:
            df, n, capped = grader.preview(sql, limit=limit)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"{n:,}{'+' if capped else ''} row(s)" + (f", showing {limit}" if n > limit else ""))
        except Exception as e:  # noqa: BLE001
            st.error(_md(f"DuckDB couldn't run that:\n\n{e}"))


def page_career() -> None:
    st.title("📈 Career")
    state = progress.load_state()
    skills = tomllib.loads(SKILLS_FILE.read_text(encoding="utf-8")).get("skill", []) if SKILLS_FILE.exists() else []
    existing = {m.name for m in progress.list_modules()}
    done = {m.name for m in progress.list_modules() if progress.is_module_done(m, state)}

    def status(skill: dict) -> str:
        mods = skill["modules"]
        if all(m in done for m in mods):
            return "evidenced"
        if any(m in done for m in mods):
            return "partial"
        if not any(m in existing for m in mods):
            return "upcoming"
        return "in progress"

    counts = {"evidenced": 0, "partial": 0, "in progress": 0, "upcoming": 0}
    for s in skills:
        counts[status(s)] += 1
    c1, c2, c3 = st.columns(3)
    c1.metric("Skills evidenced", f"{counts['evidenced']}/{len(skills)}")
    c2.metric("Partial / in progress", counts["partial"] + counts["in progress"])
    c3.metric("Upcoming", counts["upcoming"])
    st.progress(counts["evidenced"] / len(skills) if skills else 0.0)

    rungs = []
    for s in skills:
        if s["rung"] not in rungs:
            rungs.append(s["rung"])
    icons = {"evidenced": "✅", "partial": "🟡", "in progress": "🔵", "upcoming": "▫️"}
    for rung in rungs:
        st.subheader(rung)
        for s in [x for x in skills if x["rung"] == rung]:
            st_ = status(s)
            with st.expander(f"{icons[st_]} {s['name']}  ·  {', '.join(s['modules'])}"):
                st.markdown(f"**At work:** {s['at_work']}")
                st.markdown(f"**Interview question:** {s['interview']}")
                st.caption(f"id: {s['id']}  ·  status: {st_}")

    st.subheader("This phase's move at work")
    nxt = _current_module(state)
    phase = (nxt.name[:2] if nxt else "99")
    moves = {
        "00": "Put one shared SQL query into a git repo with a one-line README. Small, visible, a habit people notice.",
        "01": "Review your team's five most-used reports for stated grain and a deterministic tie-breaker on top-N visuals. Write down what you find.",
        "02": "Replace one Excel step in your workflow with a Polars script that lives in git.",
    }
    st.info(moves.get(phase, "Finish the current module, then see docs/career-path.md §3 for this phase's move."))
    st.caption("Full ladder, portfolio guidance, certifications and the 90-day cadence: Docs page → career-path.")


def page_docs() -> None:
    st.title("📚 Docs")
    files = [ROOT / "PLAN.md", ROOT / "README.md", *sorted(DOCS_DIR.glob("*.md"))]
    files = [f for f in files if f.exists()]
    chosen = st.selectbox("Document", files, format_func=lambda p: p.relative_to(ROOT).as_posix())
    st.markdown(chosen.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- navigation

PAGES = [
    st.Page(page_dashboard, title="Dashboard", icon="🏈", default=True),
    st.Page(page_module, title="Module", icon="🧩", url_path="module"),
    st.Page(page_review, title="Review", icon="🔁", url_path="review"),
    st.Page(page_notes, title="Notes", icon="📝", url_path="notes"),
    st.Page(page_sql, title="SQL", icon="🗄️", url_path="sql"),
    st.Page(page_career, title="Career", icon="📈", url_path="career"),
    st.Page(page_docs, title="Docs", icon="📚", url_path="docs"),
]
try:
    nav = st.navigation(PAGES, position="top")
except Exception:  # noqa: BLE001 — older Streamlit without top navigation
    nav = st.navigation(PAGES)
nav.run()
