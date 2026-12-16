# NFL Data Lab — the master plan

**Goal:** grow from data analyst to senior analyst / analytics engineer by building one real
project: an NFL data platform fed from open data (nflverse releases + the Sleeper API), landed
in a local data lake, modeled into a DuckDB warehouse with dbt, served to Power BI and a
Streamlit app, with an AI "ask a question" feature on top. The repo doubles as a public
portfolio, and every module maps to a rung on the ladder in [docs/career-path.md](docs/career-path.md).

**How learning works here:** each module is a README lesson + exercises with TODOs + a
`uv run lab check` grader that tells you *what kind* of thing is wrong (not the answer) +
tiered hints that never spoil + a spaced-review deck + Claude and a staff of specialist coaches
who review your work but won't write it. Every module ends with reflection questions, an
"at work" section mapping the skill onto Snowflake / Databricks / Power BI, an "AI in the loop"
exercise about using AI well for that skill, and a "show it at work" move.

Two habits run through everything: **statistical thinking** (is this signal or noise? how
sure am I?) and **double-checking** (reconcile every number to something independent before
anyone sees it). They're introduced piece by piece, then made mandatory from Module 07 via
the [analysis-QA checklist](docs/analysis-qa.md).

Modules are generated one at a time as you finish the previous one so they can adapt to
what was hard and what was easy. Only Modules 00 and 01 exist right now.

## Learning science built in (why the lab is shaped the way it is)

Retention is the goal, not coverage. Each mechanic below exists because the research says it
works, and each is wired into the tooling so you don't have to remember to do it.

| Principle | What the research says | How the lab does it |
|-----------|------------------------|---------------------|
| **Retrieval practice** | Pulling an idea out of memory strengthens it far more than re-reading it | `lab review` cards ask before they tell; "write it from memory" prompts; hints stop short of the answer |
| **Spacing** | Reviews spread over days beat the same minutes spent in one sitting | Each module ships `review.toml`; cards return on a Leitner schedule (1, 3, 7, 14, 30 days) |
| **Interleaving** | Mixing topics feels harder and transfers better than blocked practice | The review deck mixes all started modules; from Module 02 on, each module has two **throwback** exercises using an earlier skill on new data |
| **Generation and prediction** | Committing to an answer before seeing it (even a wrong one) improves learning and calibration | `lab check ... --rows N`: predict the row count and state the grain before you run; your calibration score is tracked |
| **Faded worked examples** | Novices learn from complete examples; experts learn from solving; fade the scaffolding as skill grows | READMEs show a full worked example on a *different* table; hint tiers go concept → structure → skeleton with blanks |
| **Elaboration / teach-back** | Explaining why, and connecting to what you already know, builds durable understanding | Reflection questions ask you to explain to a Power BI teammate and to name where it would bite at work; NOTES.md is the record |
| **Desirable difficulty** | Struggle that ends in success is where learning happens; struggle that ends in rescue isn't | Checks diagnose (which rows, which column) without revealing values; three hint tiers; Claude diagnoses stuck-ness rather than rescuing |
| **Error-driven learning** | Specific feedback on a specific mistake beats generic correction | Known-mistake fingerprints ("every diff equals sack yardage: that's a definition") |
| **Metacognition** | Knowing what you know (and don't) directs effort | The app shows calibration, hints used, cards mastered, and skills evidenced, not just "passed" |

**Daily cadence (intensive pace):** 10 minutes of `lab review` first (the phone is fine for this),
then module work. The review minutes are what make week 3's SQL still available in week 13's capstone.

## The ritual (per exercise)

1. Read the module README section for the concept. Look at the worked example; don't copy it.
2. **Write the grain sentence** ("one row = one team") and **predict the row count** before you write SQL.
3. Attempt the exercise. Run your query yourself first (`uv run lab sql -f ...` or the app's Run button).
4. `uv run lab check 01 ex03 --rows 32`: read the feedback (it names which of *your* rows or columns are off), fix, repeat.
   If your prediction was wrong, say *why* in one sentence before touching the query.
5. Stuck for 10+ minutes? Write down what you'll try differently, *then* `uv run lab hint 01 ex03` (one tier at a time; `--show` re-reads unlocked tiers).
6. Still stuck, or passed but unsure *why*? Paste it to Claude and ask for a **review**, not the answer.
7. From Module 07 on: fill in the [analysis-QA checklist](docs/analysis-qa.md) for each analytical exercise before calling it done.
8. When the module is DONE: answer the reflection questions in `modules/NN/NOTES.md`, add two interview questions
   you can now answer, pick this phase's "show it at work" move from [docs/career-path.md](docs/career-path.md),
   commit with a meaningful message, and keep doing `lab review` daily: that's when it becomes yours.

## The app

`uv run lab app` opens the progress app (Streamlit): dashboard, exercise workbench (task, editor, predict, run,
check, hints), review deck, notes, SQL scratchpad, career ladder, and the docs. `uv run lab app --phone` makes
it reachable from your iPhone on the same Wi-Fi (Tailscale for away from home): see
[docs/phone-access.md](docs/phone-access.md). Progress lives in `.lab/state.json` on the PC either way.

## Curriculum

### Phase 1 — Foundations (frozen 2024 snapshot in `data/learning/nfl.duckdb`)

| # | Module | You'll be able to… | At work |
|---|--------|--------------------|---------|
| 00 | Setup & tooling | Run uv/DuckDB/git, init the repo, push to GitHub, run the app | Local dev setup every engineer does |
| 01 | SQL foundations on DuckDB | Filter, aggregate, join, CTEs, window functions, CASE, NULL handling, profiling, reconciling two sources | Snowflake SQL is ~identical |
| 02 | Python + Polars foundations | Read parquet, select/filter/group_by/join, expressions, lazy frames, DuckDB ↔ Polars (+ 2 SQL throwbacks) | PySpark on Databricks shares the API style |

### Phase 2 — Build the pipeline (your code in `src/nfl_pipeline/`)

| # | Module | You'll be able to… | At work |
|---|--------|--------------------|---------|
| 03 | APIs & ingestion → Bronze | Call a REST API with httpx, paginate, retry, land raw files partitioned by date, idempotent runs, logging, config | Fivetran/Airbyte do this; you'll know what they're doing |
| 04 | Cleaning & data quality → Silver | Typed schemas, dedup, player-ID crosswalk, pytest data tests, data contracts | Silver layer in a medallion lakehouse |
| 05 | Warehouse modeling → Gold with dbt | Kimball star schema (dim_player, dim_team, dim_game, fact_play, fact_player_game), dbt models/tests/docs, incremental models | dbt on Snowflake/Databricks |
| 06 | Orchestration & operations | One-command pipeline run, backfills, scheduling, run logs, partition pruning, Parquet tuning | Airflow/Dagster concepts, without the install |

### Phase 3 — Statistics, analytics & semantics

From here on, every analytical exercise is DONE only when the
[analysis-QA checklist](docs/analysis-qa.md) is filled in for it (reconciliation, sanity
bounds, uncertainty, sensitivity). The grader checks for the reconciliation query, not just
the answer.

| # | Module | You'll be able to… | At work |
|---|--------|--------------------|---------|
| 07 | Statistical thinking for analysts | Distributions and variance (why medians and percentiles beat means), sample size and noise in 17-game seasons, bootstrap confidence intervals, hypothesis tests done honestly and the multiple-comparisons trap, correlation vs causation and Simpson's paradox, regression basics with hold-out data; the full QA checklist applied to a real question | Telling signal from noise; stating uncertainty to stakeholders; not shipping a "trend" that's chance |
| 08 | Analytical models I: player evaluation | EPA/play, success rate, CPOE, stability & regression to the mean, aging curves, percentiles, with intervals | Metric design, window functions in anger |
| 09 | Analytical models II: fantasy | Scoring from scratch, usage metrics (target share, WOPR), rolling baselines, projection evaluation (MAE, calibration), Sleeper trending joins | Forecast vs actual, evaluation discipline |
| 10 | Analytical models III: draft & roster | Draft value curves, hit rates by round/position, AV, contract surplus value, confounders in draft data | Cohort analysis, survivorship bias |
| 11 | Semantic model & BI | Metric definitions in YAML, conformed dimensions, Power BI model on gold (relationships, DAX measures that mirror SQL), naming/docs; then turn on Copilot in Power BI and compare its answers before and after documentation | The Power BI semantic model at your job |

### Phase 4 — AI & capstone

| # | Module | You'll be able to… | At work |
|---|--------|--------------------|---------|
| 12 | AI-readable data with your local Qwen (HUB) | Call HUB's Qwen4-35B through its OpenAI-compatible API from Python (token in `.env`, thinking on/off); publish your gold layer into HUB's **data lake** so its DuckDB page and the model can query it; build the **context package** an AI needs to analyze a warehouse (data dictionary generated from DuckDB `information_schema` + dbt docs, metric definitions, grain and join rules, sample rows, business glossary, worked examples) and measure how answer quality changes as you add each piece; point HUB's **AI ingest agent** at raw NFL files and compare its guessed tables to the silver layer you designed by hand; use **structured outputs** (JSON schema) to turn messy text into table rows (injury reports, play descriptions) and validate them; build a small eval set with ground truth and score the model honestly | The same context package is what Power BI Copilot reads (descriptions, synonyms, measures) and what a Claude Enterprise Project or Snowflake Cortex Analyst needs; you'll know what to feed your work tools and how to prove whether it's working |
| 13 | AI in the analyst workflow | Apply [docs/ai-at-work.md](docs/ai-at-work.md) end to end: prompt for SQL drafts and verify them with the QA checklist, AI code review, generate tests/docs, catch hallucinated columns, compare local Qwen vs Claude on the same eval set, document the AI step in a PR, and write the governance note you'd give your team | How to use Copilot / enterprise Claude without shipping wrong numbers, and how to be the person who sets that standard |
| 14 | Capstone: ask-the-data app | Streamlit app: natural-language question → LLM (Claude API, with your local Qwen as a swappable backend) → SQL over gold, grounded in the Module 12 context package, with validation guardrails; Power BI report; portfolio write-up and README for a hiring manager's three-minute scan | Shippable portfolio piece |

## Career growth (the point of all this)

[docs/career-path.md](docs/career-path.md) is the full version. In short:

- **The ladder:** Analyst (Modules 01–02) → Senior Analyst (07–10: methodology, uncertainty, reconciliation)
  → Analytics Engineer (04–06, 11: modeled, tested, documented layers) → Data Engineer option (03, 04, 06)
  → AI-literate at any rung (12–14).
- **Skills ladder:** `src/lab/skills.toml` lists 17 skills with the modules that evidence them; the app's
  Career page shows which you've earned, the interview question each one answers, and the at-work framing.
- **Show it at work after each phase:** a grain/tie-breaker review of existing reports after Module 01; a
  versioned Polars script replacing an Excel step after 02; a data dictionary after 03–04; a star-schema
  prototype after 05–06; a "how sure are we?" line in every deliverable after 07; a context-package demo
  inside your licensed AI tools after 12.
- **Portfolio:** the GitHub repo, with a README a hiring manager can scan in three minutes, three analysis
  write-ups, and commit messages that show intent. Certifications (PL-300, dbt, SnowPro, Databricks DE) line
  up with Modules 11, 06, 05, 06 if you want them.
- **90-day cadence:** weeks 1–2 Modules 00–02; 3–5 Modules 03–05; 6–7 Modules 06–07; 8–10 Modules 08–11;
  11–13 Modules 12–14.

## AI at work (Copilot and enterprise Claude)

[docs/ai-at-work.md](docs/ai-at-work.md) is the playbook the lab practices: context packages, verify-like-a-
reviewer, prompt patterns that produce testable work, where AI reliably fails (hallucinated columns, fan-out
joins, silent filter changes, invented statistics), governance (company data only in licensed tools, no secrets
in prompts), a tool-by-tool guide (Copilot in Power BI/Fabric/Excel, GitHub Copilot, Claude Enterprise and
Claude Code, Snowflake Cortex, Databricks Genie, your local Qwen), and how to turn this into promotion-grade
leverage. Modules 12–14 are its hands-on form; rule 5 in `CLAUDE.md` applies it to every module.

## Coaching staff

`.claude/agents/` holds specialist coaches (`sql-coach`, `polars-coach`, `pipeline-engineer`,
`warehouse-modeler`, `stats-reviewer`, `ai-workflow-coach`, `learning-scientist`, `career-mentor`,
`lab-builder`) and a `principal-coach` who synthesizes their reports into one senior-engineer verdict with a
growth-ledger line. Ask Claude for "a staff review of ex09" or "the principal's take on my Module 07 write-up";
single-topic questions get the matching specialist's voice without the ceremony. None of them write your code.

## Stack

- **Data sources:** nflverse releases (play-by-play, player stats, rosters, draft picks, contracts; via `nflreadpy` and direct parquet URLs), Sleeper public API (players, trending adds/drops, league state).
- **Lake:** local filesystem laid out like S3 (`data/bronze/<source>/<table>/dt=YYYY-MM-DD/`), Parquet.
- **Warehouse:** DuckDB (`data/gold/nfl.duckdb`) modeled with dbt-duckdb.
- **Transform:** Polars (silver), SQL/dbt (gold).
- **Serve:** Power BI Desktop (semantic model + report), Streamlit (progress app now, AI capstone later).
- **AI:** your local Qwen4-35B served by **HUB** (`Start HUB.bat` → hf-pi-launcher in WSL Ubuntu;
  UI at `localhost:8765`, OpenAI-compatible API at `localhost:8206/v1` with the token from HUB's
  `.env`), with Ollama on `localhost:11434` as a second local option, for Module 12 experiments and
  as a free swappable backend; the Claude API for the capstone. HUB's data-lake page (Parquet +
  DuckDB in `/home/brand/lake`) is where the gold layer gets published for the model to query.
  The context package you build is model-agnostic on purpose so it transfers to Copilot /
  Claude Enterprise / Cortex.
- **Engineering:** uv, pytest, git + GitHub, pre-commit later. Tailscale (optional) for phone access away from home.

## Module template (for Claude when generating the next module)

```
modules/NN_name/
  README.md        lesson with a WORKED EXAMPLE on different data, data dictionary for what's used,
                   exercises table (grain + tie-breaker stated per task), "at work", "AI in the loop",
                   reflection (teach-back + where it bites at work + two interview questions), "show it at work" move
  exercises/       starter files with TODOs (SQL files or Python modules); from 02 on, two throwback exercises
  hints.toml       [exNN] tiers = ["concept nudge", "structure", "skeleton with blanks"]  (never the answer)
  checks/test_*.py pytest checks that fail with teaching messages; fingerprints incl. per-row digests, no answers
  review.toml      8–15 spaced-review cards (concept-level answers; ≥3 recall/write kinds)
  NOTES.md         Brandon's: reflections, mistakes log, interview questions (not generated)
```
Also: add any new skill to `src/lab/skills.toml`; keep reference solutions, the generator and the e2e test in
`C:\Users\Brand\.claude\nfl-data-lab-solutions\`; run `lab doctor` to confirm the data manifest still matches.
