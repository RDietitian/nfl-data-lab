"""`uv run lab ...` — your guide rails.

    uv run lab status                   every module, what you've passed, what's due for review
    uv run lab app [--phone]            the progress app in your browser (--phone: reachable from your iPhone on Wi-Fi)
    uv run lab setup-data               download the frozen 2024 learning database
    uv run lab check 01                 grade every exercise in module 01
    uv run lab check 01 ex03 --rows 32  grade one exercise (and record your row-count prediction first)
    uv run lab hint 01 ex03             unlock the next hint (one tier at a time); --show re-reads unlocked ones
    uv run lab review                   spaced-review cards that are due today (the retention engine)
    uv run lab sql "SELECT ..."         run ad-hoc SQL against the learning DB; -f runs an exercise file
    uv run lab done 00                  mark a manual module (no exercises) complete
    uv run lab reset 01 [ex03]          forget passes/hints for a module or exercise, to redo it from scratch
    uv run lab doctor                   check your machine setup and that your data matches the checks
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

from lab import LEARNING_DB, LEARNING_MANIFEST, ROOT, grader, progress


def cmd_status(_args) -> None:
    state = progress.load_state()
    print("NFL Data Lab — progress\n")
    for module in progress.list_modules():
        exercises = progress.exercises_for(module)
        if not exercises:
            mark = "DONE" if module.name in state["manual_done"] else "    "
            print(f"  {mark} {module.name:<32} (manual: follow its README, then `lab done {module.name[:2]}`)")
            continue
        passed = progress.passed_exercises(module, state)
        done = sum(1 for e in exercises if e in passed)
        hints = sum(progress.hints_used(module, e, state) for e in exercises)
        bar = "#" * done + "." * (len(exercises) - done)
        mark = "DONE" if done == len(exercises) else "    "
        extra = f"  ({hints} hint{'s' if hints != 1 else ''} used)" if hints else ""
        print(f"  {mark} {module.name:<32} [{bar}] {done}/{len(exercises)}{extra}")
    summary = progress.review_summary(state)
    hits, total = progress.calibration(state)
    print(f"\nReview: {summary['due']} card(s) due today ({summary['new']} new), {summary['mastered']}/{summary['active']} mastered."
          + ("  -> `uv run lab review`" if summary["due"] else ""))
    if total:
        print(f"Calibration: you predicted the row count right {hits}/{total} times.")
    print("Next: open the README.md of the first module that isn't DONE, or `uv run lab app`.")


def cmd_setup_data(_args) -> None:
    from lab.data import build_learning_db

    print("Building the learning database (2024 season snapshot)...")
    build_learning_db()


def cmd_check(args) -> None:
    module = progress.find_module(args.module)
    exercises = progress.exercises_for(module)
    if not exercises:
        raise SystemExit(f"{module.name} has no graded exercises. Follow its README, then `uv run lab done {args.module}`.")
    if args.exercise:
        if args.exercise not in exercises:
            raise SystemExit(f"No exercise named '{args.exercise}' in {module.name}. Exercises: {', '.join(exercises)}")
        exercises = [args.exercise]
    if args.rows is not None and not args.exercise:
        raise SystemExit("--rows goes with a single exercise: lab check 01 ex03 --rows 32")

    from lab.data import verify_learning_db
    if verify_learning_db():
        print("WARNING: your learning database doesn't match the snapshot the checks were built on (`lab doctor`).\n")

    results = []
    for exercise in exercises:
        result = grader.grade(module, exercise)
        results.append(result)
        print(f"{'PASS' if result.ok else 'FAIL'}  {exercise}")
        if result.ok:
            progress.mark_passed(module, exercise)
        else:
            print("      " + result.message.strip().replace("\n", "\n      "))
        if args.rows is not None:
            progress.record_prediction(module, exercise, args.rows, result.rows, result.ok)
            if result.rows is None:
                print(f"      (predicted {args.rows} rows; couldn't tell how many you returned)")
            elif result.rows == args.rows:
                print(f"      Prediction: {args.rows} rows, and that's what came back. Calibrated.")
            else:
                print(f"      Prediction: you expected {args.rows} rows, got {result.rows}. Before fixing anything, say *why* in one sentence.")

    passed = sum(r.ok for r in results)
    print(f"\n{passed}/{len(results)} passed.", end=" ")
    if passed == len(results) and not args.exercise:
        print("Module complete. Before moving on: answer the reflection questions in the README, write NOTES.md, and run `lab review`.")
    elif passed == len(results):
        print("Now, without looking: what is the grain of that result, and what would break it?")
    else:
        print("Use `uv run lab hint` for a nudge, or ask Claude to review your attempt (not for the answer).")


def cmd_hint(args) -> None:
    module = progress.find_module(args.module)
    if args.show:
        unlocked = progress.unlocked_hints(module, args.exercise)
        if not unlocked:
            print(f"No hints unlocked yet for {args.exercise}. Run without --show to unlock the first one.")
            return
        for i, text in enumerate(unlocked, 1):
            print(f"Hint {i}:\n  " + text.strip().replace("\n", "\n  ") + "\n")
        return
    tier, total, text = progress.next_hint(module, args.exercise)
    if text is None:
        print(f"You've seen all {total} hints for {args.exercise} (re-read them with --show).")
        print("Next step: paste your attempt to Claude and ask for a review (not the answer).")
        return
    print(f"Hint {tier}/{total} for {module.name} {args.exercise}:\n")
    print("  " + text.strip().replace("\n", "\n  "))
    if tier < total:
        print("\nTry again before asking for the next one. Write down what you'll try differently first.")


def cmd_review(args) -> None:
    due = progress.due_cards()
    summary = progress.review_summary()
    if args.list or not due:
        print(f"{summary['due']} card(s) due today, {summary['new']} new, {summary['mastered']}/{summary['active']} mastered.")
        if not due:
            print("Nothing due. Come back tomorrow, or start the next module to add cards to the deck.")
        return
    print(f"{len(due)} card(s) due. Answer out loud or on paper BEFORE revealing. That retrieval is the whole point.\n")
    ratings = {"a": "again", "h": "hard", "g": "good", "e": "easy", "": "good"}
    for i, card in enumerate(due, 1):
        print(f"[{i}/{len(due)}] ({card['module']}, {card['kind']})\n  {card['prompt'].strip()}\n")
        try:
            input("  ... press Enter to reveal ")
            if card["answer"].strip():
                print("  " + card["answer"].strip().replace("\n", "\n  "))
            else:
                print("  (no stored answer: check yourself with `lab sql` or the README)")
            choice = input("\n  How did it go? [a]gain  [h]ard  [g]ood (default)  [e]asy  [q]uit: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nStopped. Progress on rated cards is saved.")
            return
        if choice == "q":
            print("Stopped. Progress on rated cards is saved.")
            return
        entry = progress.rate_card(card["key"], ratings.get(choice, "good"))
        print(f"  -> box {entry['box']}, next on {entry['due']}\n")
    print("Done for today. Mastery comes from the days you didn't feel like doing this and did it anyway.")


def cmd_done(args) -> None:
    module = progress.find_module(args.module)
    if progress.exercises_for(module):
        raise SystemExit(f"{module.name} has graded exercises: use `uv run lab check {args.module}` instead.")
    progress.mark_manual_done(module)
    print(f"Marked {module.name} complete. Run `uv run lab review` tomorrow: its cards are now in your deck.")


def cmd_reset(args) -> None:
    module = progress.find_module(args.module)
    progress.reset(module, args.exercise)
    print(f"Reset {module.name}" + (f"/{args.exercise}" if args.exercise else "") + ". Your .sql files were not touched.")


def cmd_sql(args) -> None:
    """Run ad-hoc SQL (or a .sql file) against the learning database and print the result."""
    if args.file:
        from lab.sqlcheck import TODO_MARKER
        text = Path(args.file).read_text(encoding="utf-8")
        sql = text.split(TODO_MARKER, 1)[1] if TODO_MARKER in text else text
    else:
        sql = " ".join(args.query)
    try:
        df, n, capped = grader.preview(sql, limit=args.limit)
    except (FileNotFoundError, ValueError) as e:
        raise SystemExit(str(e))
    except Exception as e:  # duckdb errors: show them plainly, teaching text included
        raise SystemExit(f"DuckDB couldn't run that:\n\n{e}\n\nRead the error from the top: it usually names the exact problem.")
    print(df)
    total = f"{n:,}+" if capped else f"{n:,}"
    print(f"{total} row(s) total" + (f", showing {min(args.limit, n)}" if n > args.limit else ""))


def cmd_doctor(_args) -> None:
    def line(ok: bool, label: str, fix: str = "") -> None:
        print(f"  {'ok  ' if ok else 'TODO'} {label}" + (f"\n         fix: {fix}" if not ok and fix else ""))

    def git(*argv) -> str:
        try:
            return subprocess.run(["git", *argv], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            return ""

    print("Environment check\n")
    line(sys.version_info >= (3, 12), f"Python {sys.version.split()[0]} (need 3.12+)", "uv python install 3.12")
    line(shutil.which("uv") is not None, "uv installed", "winget install astral-sh.uv")
    line(os.environ.get("PYTHONUTF8") == "1", "PYTHONUTF8=1 (prints tables correctly on Windows)",
         "setx PYTHONUTF8 1   then open a new terminal")
    has_git = shutil.which("git") is not None
    line(has_git, "git installed", "winget install Git.Git")
    if has_git:
        line(bool(git("config", "user.name")) and bool(git("config", "user.email")), "git identity set (user.name / user.email)",
             'git config --global user.name "Your Name"  and  git config --global user.email "you@example.com"')
    line(shutil.which("duckdb") is not None, "DuckDB CLI installed", "winget install DuckDB.cli")
    line(shutil.which("gh") is not None, "GitHub CLI installed (optional)", "winget install GitHub.cli")
    try:
        import streamlit  # noqa: F401
        has_app = True
    except ImportError:
        has_app = False
    line(has_app, "progress app available (streamlit)", "uv sync")

    print("\nProject check\n")
    line(LEARNING_DB.exists(), "learning database built", "uv run lab setup-data")
    if LEARNING_DB.exists():
        from lab.data import verify_learning_db
        problems = verify_learning_db()
        line(not problems, "learning database matches the check fingerprints" if LEARNING_MANIFEST.exists() else "snapshot manifest recorded",
             "ask Claude to re-fingerprint the checks (nflverse re-published 2024 data)")
        for p in problems:
            print(f"         {p}")
    is_repo = (ROOT / ".git").exists()
    line(is_repo, "project is a git repository", "git init -b main")
    if is_repo and has_git:
        line(bool(git("rev-parse", "--verify", "HEAD")), "at least one commit", 'git add . && git commit -m "Initial lab scaffold"')
        line("origin" in git("remote"), "GitHub remote configured (origin)", "git remote add origin https://github.com/<you>/nfl-data-lab.git")
        tracked = git("ls-files", "data", ".venv", ".lab")
        line(not tracked, "data/, .venv/ and .lab/ are not tracked by git", "check .gitignore, then git rm -r --cached <path>")

    print("\nPhone access (optional)\n")
    ip = _lan_ip()
    line(ip is not None, f"LAN address {ip or 'not found'} (iPhone on the same Wi-Fi uses http://{ip}:8501 while `lab app --phone` runs)")
    line(_firewall_rule_exists(), "Windows Firewall allows inbound 8501 for the app",
         'netsh advfirewall firewall add rule name="NFL Data Lab app" dir=in action=allow protocol=TCP localport=8501  (run as Administrator)')
    print("\nSee docs/phone-access.md for Tailscale (use the app away from home).")


def _lan_ip() -> str | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packets are sent; this just picks the outbound interface
            return s.getsockname()[0]
    except OSError:
        return None


def _firewall_rule_exists() -> bool:
    if sys.platform != "win32":
        return True
    try:
        out = subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", 'name=NFL Data Lab app'],
                             capture_output=True, text=True, timeout=10).stdout
        return "8501" in out
    except (OSError, subprocess.TimeoutExpired):
        return False


def cmd_app(args) -> None:
    try:
        import streamlit  # noqa: F401
    except ImportError:
        raise SystemExit("streamlit isn't installed. Run `uv sync` first.")
    app = Path(__file__).with_name("app.py")
    argv = [sys.executable, "-m", "streamlit", "run", str(app), "--server.port", str(args.port),
            "--browser.gatherUsageStats", "false", "--theme.base", "light"]
    if args.phone:
        ip = _lan_ip()
        argv += ["--server.address", "0.0.0.0", "--server.headless", "true"]
        print("Phone mode: the app is reachable from devices on your Wi-Fi.")
        print(f"  On your iPhone, open:  http://{ip or '<your-PC-IP>'}:{args.port}")
        print("  Safari > Share > Add to Home Screen makes it feel like an app.")
        if not _firewall_rule_exists():
            print("  Windows Firewall is probably blocking it: run `uv run lab doctor` for the one-line fix.")
        print("  Away from home? See docs/phone-access.md (Tailscale).\n")
    env = {**os.environ, "PYTHONUTF8": "1"}
    try:
        subprocess.run(argv, cwd=ROOT, env=env)
    except KeyboardInterrupt:
        pass


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="lab", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="progress overview").set_defaults(func=cmd_status)
    sub.add_parser("setup-data", help="build the learning database").set_defaults(func=cmd_setup_data)
    sub.add_parser("doctor", help="check your setup").set_defaults(func=cmd_doctor)

    check = sub.add_parser("check", help="grade exercises")
    check.add_argument("module")
    check.add_argument("exercise", nargs="?")
    check.add_argument("--rows", type=int, help="your prediction of how many rows the result has (calibration)")
    check.set_defaults(func=cmd_check)

    hint = sub.add_parser("hint", help="unlock the next hint tier")
    hint.add_argument("module")
    hint.add_argument("exercise")
    hint.add_argument("--show", action="store_true", help="re-read the hints you've already unlocked")
    hint.set_defaults(func=cmd_hint)

    review = sub.add_parser("review", help="spaced-review cards due today")
    review.add_argument("--list", action="store_true", help="just show the counts")
    review.set_defaults(func=cmd_review)

    done = sub.add_parser("done", help="mark a manual module complete")
    done.add_argument("module")
    done.set_defaults(func=cmd_done)

    reset = sub.add_parser("reset", help="forget progress for a module or exercise")
    reset.add_argument("module")
    reset.add_argument("exercise", nargs="?")
    reset.set_defaults(func=cmd_reset)

    sql = sub.add_parser("sql", help="run SQL against the learning database")
    sql.add_argument("query", nargs="*")
    sql.add_argument("-f", "--file")
    sql.add_argument("-n", "--limit", type=int, default=20)
    sql.set_defaults(func=cmd_sql)

    app = sub.add_parser("app", help="open the progress app")
    app.add_argument("--phone", action="store_true", help="also reachable from your phone on the same Wi-Fi")
    app.add_argument("--port", type=int, default=8501)
    app.set_defaults(func=cmd_app)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
