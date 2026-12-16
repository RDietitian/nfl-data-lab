# Using AI in your analyst role: the playbook

This is the operating manual for Microsoft Copilot (M365, Power BI/Fabric, GitHub Copilot) and
enterprise Claude (Claude for Work / Enterprise, Claude Code, Claude models inside Snowflake Cortex
and Databricks) as a data analyst who wants to be trusted with more. Everything in it is practiced
in this lab: Modules 12 and 13 are built around it, and from Module 07 on every analysis exercise
asks "if AI helped, how do you know it's right?"

The one-line version: **AI makes you faster at producing work; it does not make the work right.
Your value shifts from writing the query to owning its correctness.**

## 1. The three habits that separate "uses AI" from "is trusted with AI"

| Habit | What it looks like | What it prevents |
|-------|--------------------|------------------|
| **Context first** | You paste the schema, the grain, a few sample rows and the metric definition *before* asking for a query | Hallucinated columns, wrong joins, "revenue" meaning three different things |
| **Verify like a reviewer** | You run it, check row counts against a known total, check the grain, write one test, reconcile to a second source | Shipping a plausible wrong number with your name on it |
| **Document the AI step** | NOTES / PR description says what AI drafted, what you changed, how you verified | The "where did this number come from?" meeting six weeks later |

## 2. Context packages (the analyst's superpower)

Enterprise AI tools are only as good as what they know about *your* data. The person who builds
and maintains the team's **context package** becomes the person every AI-assisted analysis depends on.

A context package is a folder (or a Claude Project / Copilot notebook / Snowflake semantic model) with:

1. **Data dictionary** per table: grain, keys, column meanings, units, known quirks ("sacks are excluded from passing yards").
2. **Metric definitions** with the exact SQL: "conversion rate = SUM(converted) / SUM(converted + failed), third downs only".
3. **Golden queries**: 5 to 10 vetted queries with their expected row counts and totals, so the model has examples and you have reconciliation targets.
4. **Known pitfalls**: fan-out joins, late-arriving rows, timezone traps, soft-deleted records.
5. **Style rules**: naming, CTEs over nested subqueries, always a tie-breaker in ORDER BY.

You build exactly this for the NFL data in Module 12, then point your local Qwen at it. At work,
the same package goes into a Claude Project, a Copilot agent's knowledge, or a Snowflake Cortex
Analyst semantic model. The content is the asset; the tool is interchangeable.

## 3. Prompt patterns that produce verifiable work

- **Plan, then code.** "Before writing SQL, list the tables you'd use, the join keys, the grain of the result, and the filters. Wait for my OK." Catches wrong assumptions before they're buried in a query.
- **Ask for assumptions.** "State every assumption you made about the data." The model's list is your test list.
- **Ask for the test.** "Write a query that would prove this result is wrong if it is." Reconciliation on demand.
- **Ask for three readings.** For an ambiguous stakeholder request: "Give me three different interpretations of this ask and the query for each." Then *you* pick, and confirm with the stakeholder.
- **Ask for the opposite.** "Argue that this conclusion is wrong." Cheap sensitivity analysis.
- **Constrain the output.** For anything that feeds a pipeline: "Return JSON matching this schema" (Module 12 does this with your local model). Free text is for humans; structured output is for systems.
- **Dialect translation.** "Translate this DuckDB query to Snowflake; list every function that differs." Faster than remembering, and the diff list is a learning aid.

## 4. Where AI reliably helps an analyst

- Boilerplate SQL, DAX measures, Polars transformations, dbt model scaffolds and schema.yml tests
- Refactoring a 200-line query into named CTEs; explaining an inherited one
- Writing data dictionary entries, model descriptions, PR summaries, stakeholder-friendly explanations
- Generating test cases and edge cases you didn't think of
- Turning a messy Teams thread into a requirements list with open questions
- First-pass profiling code ("null rate and distinct count for every column")

## 5. Where it reliably fails (so you look there first)

- **Columns that don't exist** (the single most common failure). Always check against the real schema.
- **Joins that fan out**: the model doesn't know your key isn't unique. You check `GROUP BY key HAVING COUNT(*) > 1`.
- **Silently changed filters**: you asked for regular season, the rewrite dropped the WHERE.
- **Date and timezone logic**, fiscal calendars, week definitions.
- **Statistics that sound right**: p-values, confidence intervals and "significant" differences invented or misapplied. Module 07's checklist exists for this.
- **Dialect mixups**: DuckDB/Postgres syntax in Snowflake, T-SQL in Databricks.
- **Confident summaries of data it never saw.** If it didn't run the query, it is guessing.

## 6. Governance you must know before pasting anything

- Company data goes only into tools your company has licensed and configured (M365 Copilot with your tenant, Claude Enterprise, Cortex inside Snowflake). Consumer chat tools are for public data and your own learning.
- Know your data classification. PII, financials under embargo and customer records usually have rules about even enterprise tools.
- Never paste credentials, connection strings or tokens. The lab makes you keep the HUB token in `.env` for the same reason.
- Prefer tools that run **inside** the data platform (Cortex Analyst, Databricks Genie, Fabric Copilot): the data doesn't leave, and permissions are inherited.
- Keep a record: which model, what prompt family, what you verified. It's what a reviewer or auditor asks.

## 7. Tool-by-tool, as of late 2026

| Tool | Use it for | Watch out for |
|------|-----------|---------------|
| **Copilot in Power BI / Fabric** | Draft DAX measures and descriptions, narrative summaries, quick visuals | It leans on your semantic model's names and descriptions: a well-documented model (Module 11) makes it good, a sloppy one makes it confidently wrong |
| **Copilot in Excel** | Formula help, quick pivots, cleaning a one-off extract | Not for anything repeatable: move it to a pipeline |
| **GitHub Copilot in VS Code** | dbt models and tests, Polars code, docstrings, SQL autocompletion | Accepts hallucinated columns at typing speed; keep the schema open beside it |
| **Claude Enterprise / Projects** | A Project loaded with your context package becomes a team-specific analyst assistant; long documents; reasoning through methodology | Keep the Project's knowledge current or it will confidently use last quarter's definitions |
| **Claude Code** | Multi-file pipeline work, refactors with tests, generating dbt scaffolds, running and verifying code | Review diffs; insist on tests passing before you accept |
| **Snowflake Cortex (COMPLETE / Cortex Analyst)** | NL-to-SQL on a governed semantic model; LLM functions in SQL (classify, summarize, extract) | Cortex Analyst quality tracks the semantic model's quality: same lesson as Power BI |
| **Databricks Assistant / AI/BI Genie** | Notebook help, NL questions over curated gold tables | Point Genie at gold tables with documented columns, never at bronze |
| **Your local Qwen (the HUB)** | Private experiments, structured extraction, building and testing context packages without any data leaving your machine | Smaller models need tighter prompts and schemas; that discipline transfers up |

## 8. Turning this into career leverage

Being the analyst who can make AI *reliable* is a promotion-grade skill. Concrete moves, in order:

1. **Build the context package** for your most-used dataset at work (one afternoon). Share it. You've just made everyone's AI output better.
2. **Propose the analysis-QA checklist** (`docs/analysis-qa.md`) as the team standard for AI-assisted work. You'll be asked to review others' work: that's seniority.
3. **Demo NL-to-SQL over the semantic model** (Copilot in Power BI, or Cortex Analyst) with a before/after of documentation quality. Makes the case for Module 11's modeling discipline in business terms.
4. **Keep an evals folder**: 20 real questions with known answers. Re-run them when a tool or model changes. Nobody else will have numbers; you will.
5. **Write it up**: a short internal doc or post on what worked and failed. Visible, reusable, attributable.

## 9. What this lab makes you practice

| Lab element | Work habit it builds |
|-------------|----------------------|
| Fingerprint checks that never show the answer | Verifying output against an independent truth |
| Row-count prediction before `lab check` | Having a model of the data before trusting a tool's |
| Known-mistake messages ("every diff equals sack yardage") | Reading a systematic error as a *definition* difference |
| Module 12 context package + structured outputs + eval set | The whole enterprise AI workflow, end to end, on your own machine |
| `docs/analysis-qa.md` from Module 07 on | The review standard you'll propose at work |
