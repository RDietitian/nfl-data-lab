# Module 00 — Setup & tooling

**Goal:** a working machine, a version-controlled repo on GitHub, and the progress app running
(on your PC and your phone). Nothing fancy, but every data engineer does exactly this on day one,
and you'll use every tool here daily.

**Time:** ~45 minutes.

**Career:** evidences `git` on the skills ladder. The habit that matters most is reading
`git status` before `git add`: it's the difference between a reviewable history and `final_v2_REAL.sql`.

## What you're installing and why

| Tool | What it is | Why you care at work |
|------|-----------|----------------------|
| `uv` | Python installer + package manager + virtual envs, in one fast tool | Reproducible environments (`uv.lock`) are what keep "works on my machine" from happening |
| DuckDB CLI | An analytical SQL database in a single file; think "SQLite for analytics" | Same SQL dialect family as Snowflake; perfect for learning and for local prototypes |
| git + GitHub | Version control and hosting | Every pipeline and dbt project lives in git; PRs are how changes get reviewed |
| Streamlit (installed by `uv sync`) | Python web apps in a file | The progress app now; the capstone's "ask the data" app later; the same tool teams use for internal data apps |
| VS Code | Editor | Open the project folder; install the **Python** and **SQLTools + DuckDB driver** extensions (optional) |

## Tasks

Run `uv run lab doctor` first. It lists what's missing and the fix for each.

1. **Make Windows print Unicode.** DuckDB and Polars draw tables with box characters that
   the default Windows console encoding can't show. Run once, then open a *new* terminal:
   ```powershell
   setx PYTHONUTF8 1
   ```
2. **Install the DuckDB CLI** so you can poke at data without Python:
   ```powershell
   winget install DuckDB.cli
   ```
   Then try it (new terminal): `duckdb data/learning/nfl.duckdb` and type
   `SHOW TABLES;` then `.quit`. (You can also use `uv run lab sql "SHOW TABLES"`.)
3. **Tell git who you are** (once per machine; commits carry this name):
   ```powershell
   git config --global user.name "Your Name"
   ```
   ```powershell
   git config --global user.email "you@example.com"
   ```
4. **Initialize git** in the project folder and make your first commit. Read the output of
   `git status` before you add anything: that pause is the habit.
   ```powershell
   git init -b main
   ```
   ```powershell
   git status
   ```
   ```powershell
   git add .
   ```
   ```powershell
   git commit -m "Initial lab scaffold"
   ```
   Look at `.gitignore` and make sure you understand *why* `data/`, `.venv/` and `.lab/` are
   excluded (hint: size, reproducibility, and "never commit what the pipeline can rebuild").
5. **Create a public GitHub repo** called `nfl-data-lab` (on github.com, empty, no README)
   and push:
   ```powershell
   git remote add origin https://github.com/<your-user>/nfl-data-lab.git
   ```
   ```powershell
   git push -u origin main
   ```
   Optional: `winget install GitHub.cli` then `gh auth login` lets you do this from the terminal later.
6. **Open the progress app** and look around (Dashboard, Module, Review, Career):
   ```powershell
   uv run lab app
   ```
   Then try it from your iPhone on the same Wi-Fi with `uv run lab app --phone` (it prints the
   address; the firewall rule is in [docs/phone-access.md](../../docs/phone-access.md)). The Review
   page is the one you'll use on the phone most.
7. **Confirm and mark complete:** `uv run lab doctor` shows everything `ok` except the optional
   GitHub CLI (and the firewall line if you skipped the phone). Then:
   ```powershell
   uv run lab done 00
   ```
   That puts Module 00's four review cards into your deck. Tomorrow's `lab review` will ask about them.

## At work

On Snowflake/Databricks the "database" is remote, but the local loop is the same: a Python
env managed by a lockfile, a SQL client, and git. Teams that skip git for SQL end up with
`final_v2_REAL.sql`. Don't be that team.

**Show it at work this week:** find one SQL query your team shares by email or chat and put it in a
git repo (even a private one) with a README line saying what it's for. Small, visible, and the start
of a habit people notice.

## AI in the loop

Ask Claude: *"Explain what `uv.lock` is for and what would go wrong without it."* Then open
`uv.lock` and find the `duckdb` entry. Note how AI explanation + looking at the real file
beats either alone. That's the whole [AI-at-work playbook](../../docs/ai-at-work.md) in miniature:
the tool drafts, you verify against the real thing.

## Reflection (write answers in `modules/00_setup/NOTES.md`)

- What does `git add .` do versus `git commit`? When would you *not* want `add .`?
- Why keep data out of git? What would you do if a dataset were small and never changed?
- Explain to a teammate, in two sentences, why a lockfile matters for a pipeline that runs nightly.
