# NFL Data Lab

A hands-on learning project: building a real NFL data platform from open data to grow from data
analyst toward analytics engineer: SQL, Polars, data pipelines, lake/warehouse design, dbt,
statistical thinking, analytical and semantic modeling, Power BI, and using AI well in the loop.

Built by a data analyst, module by module, with Claude as coach (not answer key) and a staff of
specialist coaching agents. Designed around how people actually retain skills: retrieval practice,
spaced review, interleaving, prediction before feedback, hints that never spoil.

- [PLAN.md](PLAN.md): the master plan (curriculum, learning science, ritual, career growth)
- [docs/career-path.md](docs/career-path.md): the ladder, skills matrix, portfolio, interview prep
- [docs/ai-at-work.md](docs/ai-at-work.md): using Copilot and enterprise Claude without shipping wrong numbers
- [docs/analysis-qa.md](docs/analysis-qa.md): the double-check every analysis must pass
- [docs/phone-access.md](docs/phone-access.md): use the app from your iPhone
- [modules/](modules/): the work

## Quick start

```powershell
uv sync
```
```powershell
uv run lab doctor
```
```powershell
uv run lab setup-data
```
```powershell
uv run lab app
```

Then open `modules/00_setup/README.md` (or the Module page in the app).

## The lab CLI

| Command | What it does |
|---------|--------------|
| `uv run lab status` | modules, exercises passed, hints used, review cards due, calibration |
| `uv run lab app [--phone]` | the progress app; `--phone` makes it reachable from your phone on Wi-Fi |
| `uv run lab check 01 [ex03] [--rows N]` | grade exercises; `--rows` records your row-count prediction |
| `uv run lab hint 01 ex03 [--show]` | unlock the next hint tier / re-read unlocked ones |
| `uv run lab review` | spaced-review cards due today |
| `uv run lab sql "SELECT ..."` / `-f file.sql` | run SQL against the learning database |
| `uv run lab done 00` / `reset 01 [ex03]` | mark a manual module complete / redo from scratch |
| `uv run lab doctor` | machine, repo, data-snapshot and phone-access checks |

## Architecture (target)

```
nflverse releases ─┐                 ┌─ Power BI semantic model + report
Sleeper API ───────┼─> bronze (raw parquet, partitioned by load date)
                   │     └─> silver (typed, deduped, conformed IDs)  [Polars]
                   │           └─> gold (star schema in DuckDB)      [dbt]
                   │                 ├─ semantic layer (metrics YAML)
                   │                 ├─ context package for AI (data dictionary, metrics, golden queries)
                   │                 └─ Streamlit "ask the data" app (Claude API / local Qwen)
```

## Modules

| # | Module | Status |
|---|--------|--------|
| 00 | Setup & tooling | available |
| 01 | SQL foundations on DuckDB | available |
| 02–14 | Polars → ingestion → cleaning → dbt star schema → orchestration → statistics → player / fantasy / draft analytics → semantic model & BI → AI-readable data (local Qwen) → AI workflow → capstone | generated as the previous one is finished |
