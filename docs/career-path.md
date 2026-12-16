# Career path: from data analyst to the next rung, with this lab as the evidence

You are a data analyst who works in Power BI, Excel, and Snowflake/Databricks. The realistic next
rungs are **Senior Analyst**, **Analytics Engineer**, and (if you want the infrastructure side)
**Data Engineer**. This lab is designed so that finishing it leaves you with *proof* for each,
not just knowledge. The app's **Career** page tracks which skills you've evidenced.

## 1. The ladder and what actually changes at each rung

| Rung | What you own | What they test for in interviews | Where it's built here |
|------|--------------|----------------------------------|-----------------------|
| **Analyst** (you now) | Answering questions correctly with SQL and BI tools | SQL fluency, grain, joins, window functions; explaining a result | Modules 01, 02 |
| **Senior Analyst** | Methodology and judgment: knowing when a number is wrong, uncertainty, telling the story | Reconciliation, statistical thinking, "how do you know?", stakeholder communication | Modules 07, 08, 09, 10 + the QA checklist |
| **Analytics Engineer** | The modeled, tested, documented layer that analysts and BI depend on (dbt, star schemas, semantic models) | Kimball modeling, dbt tests/docs, incremental models, CI, semantic layer design | Modules 04, 05, 06, 11 |
| **Data Engineer** | Ingestion, orchestration, data quality at scale, platform | APIs, idempotent pipelines, medallion architecture, scheduling, observability, Parquet/lakehouse | Modules 03, 04, 06 |
| **AI-literate (any rung, 2026+)** | Making AI-assisted work reliable: context packages, structured outputs, evals | "How do you verify AI output?", governance awareness, a working demo | Modules 12, 13, 14 + `docs/ai-at-work.md` |

The jump from Analyst to Senior/Analytics Engineer is less about new syntax and more about **owning
correctness and reusability**. That's why this lab grades with fingerprints you can't see, makes you
predict row counts, and insists on reconciliation: those are senior habits, drilled early.

## 2. Skills matrix

Each skill has an id that the lab tracks (see `src/lab/skills.toml`). A skill is "evidenced" when the
modules listed are DONE *and* the portfolio artifact exists in your repo.

| Id | Skill | Rung | Evidenced by | Portfolio artifact |
|----|-------|------|--------------|--------------------|
| sql-core | Aggregation, grain, joins, NULL semantics, deterministic ordering | Analyst | 01 | `modules/01_sql_foundations/` with your NOTES.md |
| sql-window | Window functions, top-N per group, QUALIFY | Analyst | 01 | ex05 + a review card you can answer cold |
| reconcile | Reconciling two sources and explaining a systematic difference | Senior | 01, 09 | ex09 write-up in NOTES.md |
| polars | DataFrame transformations with lazy evaluation, expressions, joins | Analyst → AE | 02 | Module 02 exercises |
| ingest | Pulling from APIs and files into a bronze layer, idempotently | DE | 03 | `src/nfl_pipeline/ingest/` |
| clean | Typing, deduplication, validation, silver layer with data tests | AE / DE | 04 | `src/nfl_pipeline/silver/` + tests |
| model-star | Dimensional modeling: facts, dimensions, SCDs, conformed dims | AE | 05 | dbt project with documented star schema |
| dbt | dbt models, tests, docs, sources, incremental logic | AE | 05, 06 | `dbt/` with passing `dbt build` |
| orchestrate | Scheduled, observable, re-runnable pipeline | DE | 06 | Orchestration config + run log |
| stats | Uncertainty, sample size, regression to the mean, multiple comparisons | Senior | 07 | Filled QA checklists |
| analysis | Framing, sanity bounds, sensitivity, a defensible conclusion | Senior | 08, 09, 10 | Three analysis write-ups |
| semantic | Semantic model / metrics layer that BI consumes correctly | AE | 11 | Power BI model + measures doc |
| bi | Power BI report on a star schema with documented measures | Analyst → Senior | 11 | `.pbix` + screenshots in README |
| ai-context | Context package + structured outputs + eval set for an LLM | AI-literate | 12 | `context/` folder + eval results |
| ai-workflow | Verified AI-assisted analysis, documented | AI-literate | 13 | NOTES with the AI section filled |
| ai-build | Shipping an AI feature (ask-the-data app) with guardrails | AI-literate | 14 | Streamlit capstone |
| git | Branches, commits with intent, PRs, a public portfolio | All | 00 onward | GitHub repo with history |

## 3. How to turn modules into visible growth at work (while you're still doing the lab)

Don't wait until the end. Each phase has a move you can make at work within a week of finishing it.

- **After Module 01:** propose a tie-breaker and grain review of the team's top 5 reports. Find one wrong number. (You will.)
- **After Module 02:** replace one Excel step in your workflow with a Polars script that's versioned in git.
- **After Modules 03 to 04:** write the data dictionary for your most-used table, with grain and quirks. Share it.
- **After Modules 05 to 06:** model one messy report's data as a small star schema in dbt (or plain SQL views if dbt isn't available). Show the before/after query complexity.
- **After Module 07:** add a "how sure are we?" line to every analysis you deliver. Expect pushback, then expect to be asked to review others' work.
- **After Modules 08 to 10:** present one analysis using the QA checklist structure. Reconciliation first, conclusion last.
- **After Module 11:** rebuild one Power BI report on the star schema; document every measure. Then turn on Copilot and compare its answers before and after documentation.
- **After Modules 12 to 14:** demo the context package idea on company data (inside the licensed tools). This is the "we should let Brandon lead that" moment.

## 4. Portfolio and resume

The GitHub repo is the portfolio. Make it readable by a hiring manager in three minutes:

1. Root README with an architecture diagram, what each layer does, and three screenshots (Power BI, Streamlit, a dbt lineage graph).
2. One `ANALYSES.md` linking your three write-ups (player evaluation, fantasy, draft) with the reconciliation and uncertainty sections visible.
3. Commit history that shows intent ("Add silver dedup test for duplicate play_ids" beats "updates").

Resume bullets write themselves from the skills matrix. Pattern: *built X using Y, verified by Z, resulting in W*.
Example: "Built a medallion-architecture NFL data pipeline (nflverse + Sleeper API → DuckDB/Parquet → dbt star schema → Power BI), with 40+ dbt tests and reconciliation against official totals."

## 5. Certifications (optional, after the modules that cover them)

Certifications don't replace the portfolio but they get past filters. Each lines up with lab content:

| Certification | After module | Why it fits |
|---------------|--------------|-------------|
| Microsoft PL-300 (Power BI Data Analyst) | 11 | Semantic models, DAX, star schemas: exactly Module 11 |
| dbt Analytics Engineering Certification | 06 | Models, tests, docs, incremental, deployment |
| SnowPro Core | 05 | Warehouse concepts; the SQL you've practiced is Snowflake's dialect |
| Databricks Data Engineer Associate | 06 | Medallion architecture, Delta tables, orchestration; your bronze/silver/gold map directly |

## 6. Interview readiness

Every module's review deck includes "recall" cards. By the end you'll have ~150 cards you can answer
cold: that *is* interview prep. Add to it: after each module, write two interview questions you could
now answer that you couldn't before, into `modules/NN/NOTES.md`. The Career page in the app collects them.

Common senior/AE interview questions this lab covers directly:

- "A report's total doesn't match finance's. Walk me through what you do." (reconcile, Module 01/09)
- "What's the grain of this fact table? What breaks if you join it to that dimension?" (model-star)
- "How would you make this pipeline safe to re-run?" (ingest/orchestrate: idempotency)
- "Two players' averages differ by 0.3. Is that real?" (stats)
- "How do you use AI in your work, and how do you know its output is right?" (ai-workflow)

## 7. A 90-day cadence (intensive pace)

| Weeks | Modules | Growth move at work |
|-------|---------|---------------------|
| 1–2 | 00, 01, 02 | Grain/tie-breaker review of existing reports |
| 3–5 | 03, 04, 05 | Data dictionary; first dbt/star-schema prototype |
| 6–7 | 06, 07 | Re-runnable pipeline; "how sure are we?" line in deliverables |
| 8–10 | 08, 09, 10, 11 | One analysis in QA-checklist form; Power BI on the star schema |
| 11–13 | 12, 13, 14 | Context package demo; capstone; portfolio README |

Retention is the quiet multiplier: 10 minutes of `lab review` a day keeps weeks 1 to 5 alive in week 13,
when the capstone needs all of it at once.
