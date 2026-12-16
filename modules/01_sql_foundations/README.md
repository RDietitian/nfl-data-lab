# Module 01 — SQL foundations on DuckDB

**Goal:** write the SQL an analyst writes every day — filter, aggregate, join, layer logic
with CTEs, rank with window functions, handle NULLs — against real NFL data, and learn to
*check your own work* by reasoning about grain and row counts.

**Data:** `data/learning/nfl.duckdb` — a frozen snapshot of the 2024 season
(`uv run lab setup-data` if you haven't). Frozen means the correct answers never change.

**Time:** intensive pace, 1–2 sittings. 9 exercises. Then 10 minutes a day of `lab review`.

**Career:** evidences `sql-core`, `sql-window` and `reconcile` on the skills ladder (see the
app's Career page). "What's the grain?" is the question that gets analysts trusted.

## How to run SQL

Any of these work. Use whichever feels fastest; you'll use all of them at work.

```powershell
uv run lab app
```
(the exercise workbench: task, editor, predict, run, check, hints in one place)
```powershell
uv run lab sql "SELECT * FROM schedules LIMIT 5"
```
```powershell
uv run lab sql -f modules/01_sql_foundations/exercises/ex01.sql
```
```powershell
duckdb data/learning/nfl.duckdb
```
(In the DuckDB CLI: `.tables`, `DESCRIBE pbp;`, `.quit`.)

## The ritual for every exercise

1. Say the **grain** out loud: "one row = one ____".
2. **Predict the row count.** Write the number down.
3. Write the query. Run it yourself.
4. `uv run lab check 01 ex01 --rows <your prediction>`. The checker tells you what *kind* of
   thing is off and which of your rows or columns differ, never the right values. If your
   prediction missed, explain why in one sentence *before* editing.
5. Stuck 10+ minutes: write what you'll try differently, then `uv run lab hint 01 ex01`
   (`--show` re-reads hints you've already unlocked). Three tiers; the last is a skeleton with blanks.
6. Passed? Before moving on: what would break this query? (A NULL? A tie? A duplicate key?)

## The tables

| Table | Grain (one row = …) | Rows | Key columns you'll need |
|-------|---------------------|------|-------------------------|
| `schedules` | one game | 285 | `game_id`, `season`, `game_type` (`REG`, `WC`, `DIV`, `CON`, `SB`), `week`, `home_team`, `away_team`, `home_score`, `away_score`, `total`, `result` |
| `pbp` | one play | 49,492 | `game_id`, `play_id`, `season_type` (`REG`/`POST`), `week`, `posteam` (offense), `defteam`, `play_type` (`pass`, `run`, `punt`, `kickoff`, …, NULL), `epa`, `success`, `down`, `ydstogo`, `yards_gained`, `passing_yards`, `third_down_converted`, `third_down_failed`, `passer_player_id`, `rusher_player_id`, `receiver_player_id` |
| `player_stats` | one player in one game | 18,983 | `player_id`, `player_display_name`, `position`, `team`, `season_type`, `week`, `passing_yards`, `receiving_yards`, `rushing_yards`, `targets`, `receptions`, `target_share`, `fantasy_points`, `fantasy_points_ppr` |
| `players` | one player (all-time) | 26,513 | `gsis_id` (joins to `player_stats.player_id`), `display_name`, `position`, `college_name`, `birth_date`, `draft_year`, `draft_round`, `draft_pick`, `rookie_season` |
| `draft_picks` | one draft pick (1980–) | 12,927 | `season`, `round`, `pick`, `team`, `gsis_id`, `pfr_player_name`, `position`, `w_av` (career value), `probowls`, `allpro` |

**Grain is the most important word in this module.** Before you write a query, say out loud
what one row of the *result* represents. Most wrong answers are grain mistakes.

**EPA** = Expected Points Added: how much a play changed the offense's expected points.
Positive is good for the offense. It's the standard efficiency metric in NFL analytics.

## Worked example (not an exercise; different table on purpose)

*Question:* how many picks did each team make in the 2024 draft, most first; ties by team name.

1. Grain: one row = one team that picked in 2024. Prediction: 32 rows (every team picks at
   least once… do they? Teams trade away whole drafts rarely, so 32 is my bet).
2. Query:
   ```sql
   SELECT team, COUNT(*) AS picks
   FROM draft_picks
   WHERE season = 2024
   GROUP BY team
   ORDER BY picks DESC, team
   ```
3. Run it: 32 rows. Prediction held. Top of the list has 12 picks: plausible (7 rounds + compensatory picks + trades).
4. What would break it? A team abbreviation that changed mid-history (`OAK` vs `LV`) would split one
   franchise into two rows in other seasons. For 2024 alone it's safe; for a multi-season version you'd
   need a crosswalk. That's the kind of note that goes in NOTES.md.

Every exercise below follows the same four beats. The example used `draft_picks` so that nothing
here is an answer to anything you're asked.

## Concepts, in order

### 1. SELECT → WHERE → ORDER BY → LIMIT (ex01)
SQL is declarative: you describe the result, the engine figures out how. Logical order of
evaluation (which differs from how you write it): `FROM` → `WHERE` → `GROUP BY` → `HAVING` →
`SELECT` → `ORDER BY` → `LIMIT`. This is why you can't use a `SELECT` alias inside `WHERE`
(DuckDB actually lets you, Snowflake also does; Postgres doesn't — know the rule anyway).
Always add a tie-breaker to `ORDER BY` so results are deterministic. This isn't pedantry:
two 2024 teams threw for exactly the same yards, and two WRs are tied at 240.9 PPR points
right at the 12th/13th cutoff in ex08. Without a tie-breaker, `LIMIT 12` returns a different
player on different runs. At work that's a dashboard that changes when nobody touched it.

### 2. GROUP BY and aggregates (ex02, ex03)
`GROUP BY` collapses rows to one per group; every non-aggregated column in `SELECT` must be
in the `GROUP BY`. Choosing the group *is* choosing the grain. `COUNT(*)` counts rows;
`COUNT(col)` counts non-NULL values; `AVG` ignores NULLs (so `AVG(epa)` over plays with
NULL epa silently drops them — decide if that's what you want). `ROUND(x, 3)` for presentation.
DuckDB extras you'll love: `GROUP BY ALL`, `SELECT * EXCLUDE (col)`, `COUNT(*) FILTER (WHERE …)`.
Snowflake has `GROUP BY ALL` too.

### 3. JOIN (ex04)
`JOIN … ON` matches rows across tables. Before joining, ask: *is the key unique on at least
one side?* If not, rows multiply (a "fan-out") and your sums inflate. `players.gsis_id` is
unique per player; `player_stats.player_id` is not (one row per game). Joining them is
safe: many-to-one. Use table aliases (`p`, `pl`) and prefix every column.
`INNER JOIN` drops non-matches; `LEFT JOIN` keeps the left side with NULLs. A join with no
`ON` (or `FROM a, b` with no WHERE) is a cross join: every row with every row. The checker
stops you at 10,000 rows if that happens; Snowflake would happily bill you for it.

### 4. CTEs and window functions (ex05)
A CTE (`WITH name AS (…)`) names an intermediate result so you build in steps: aggregate
first, then rank. Window functions compute over a set of rows *without collapsing them*:
`ROW_NUMBER() OVER (PARTITION BY team ORDER BY yards DESC)`. `ROW_NUMBER` always gives
1,2,3; `RANK` ties share a number and skip; `DENSE_RANK` ties share and don't skip.
"Top N per group" = CTE with a window function + `WHERE rn = 1`. You can't filter on a window
function in the same `SELECT`'s `WHERE` (it's computed after `WHERE`), hence the CTE.
DuckDB also has `QUALIFY rn = 1` — and so does Snowflake. Learn both. The checker insists on
a window function here even if a MAX + join gets the same rows: the pattern is the point.

### 5. Conditional logic and rates (ex06)
`CASE WHEN … THEN … ELSE … END` inside aggregates gives you conditional sums
("how many third downs were converted"). A rate is `SUM(successes) / SUM(attempts)`; make
sure you're not doing `AVG` of a column that's NULL (or zero) on irrelevant rows unless you mean to.
Integer division: in DuckDB `/` returns a float; in some databases `1/2 = 0`. Cast to be safe.

### 6. NULLs and profiling (ex07)
`NULL` means "unknown", not zero. `NULL = NULL` is not true; use `IS NULL`. The first thing
you do with a new table at work is profile it: row counts, distinct keys, NULL rates. This
exercise is that habit. When the checker says one *column* of your single row is off, that's
the one to re-read.

### 7. Putting it together (ex08)
Filter + aggregate + derived ratio + round + order + limit. A real fantasy leaderboard.

### 8. Reconciliation: your first double-check (ex09)
How do you know a number is right? You compute it a second way, from a second source, and
the two agree. `player_stats` is derived from `pbp`, so team passing yards from each must
match exactly. Build both sides as CTEs at the same grain, join, subtract. When the diff
isn't zero, you've learned something about a *definition* (here: what counts as passing
yards) that you'd otherwise have shipped wrong. This is section 3 of
[docs/analysis-qa.md](../../docs/analysis-qa.md), the checklist every analysis from Module 07
on must pass. Start the habit now.

## Exercises

Open each file in `exercises/` (or the app's Module page), read the task comment, write your
query under `-- YOUR QUERY BELOW`, run it yourself, then `uv run lab check 01 exNN --rows N`.

| Exercise | Task | Concept |
|----------|------|---------|
| ex01 | High-scoring regular-season games | filter, sort |
| ex02 | Team passing yards | GROUP BY, SUM |
| ex03 | Offensive efficiency: EPA per play | GROUP BY, AVG, ROUND, multi-filter |
| ex04 | Top receivers and their colleges | JOIN |
| ex05 | Each team's leading passer | CTE, ROW_NUMBER |
| ex06 | Third-down conversion rate | conditional aggregation, rates |
| ex07 | Profile the play-by-play table | COUNT variants, NULLs |
| ex08 | PPR fantasy WR leaderboard | everything |
| ex09 | Reconcile passing yards from two sources | CTEs, join, double-checking |

The checker tells you whether your column names, row count, or values are off; which of
*your* rows (by first column) or which column don't match; and it recognizes a few common
wrong answers (forgetting the regular-season filter, `COUNT(col)` for a NULL count, summing
`yards_gained` as passing yards) and says so. It also insists on the technique each task names
(a JOIN, a window function, ROUND) even when another route gets the same rows.

## Retention

Finishing the nine exercises puts 13 cards from `review.toml` into your deck. `uv run lab review`
(or the app's Review page, which works on your phone) serves what's due: concepts like evaluation
order and NULL semantics, and "write it from memory" prompts on *different* questions. Ten minutes
a day. The cards come back at 1, 3, 7, 14 and 30 days; what you can still answer in a month is what
you actually learned.

## At work

- Everything here is valid Snowflake SQL with at most cosmetic changes. Databricks SQL too.
- In Power BI, `GROUP BY` ≈ a visual's "rows" fields; a measure ≈ the aggregate expression.
  Knowing the SQL makes DAX far less mysterious.
- "What's the grain?" is the question that separates analysts who get trusted from those who
  ship a double-counted number once.
- **Show it at work this week:** pick the five most-used reports on your team and check two things
  on each: is the grain of the underlying query stated anywhere, and does the top-N visual have a
  deterministic tie-breaker? Write down what you find. You will find something.

## AI in the loop

Pick one exercise you've *already passed*. Ask Claude (or any AI) to write it from the task
description alone, **without** showing your answer. Then:
1. Run the AI's query. Does it pass `lab check`? If not, what did it get wrong?
2. Did it use a column that doesn't exist? (This is the #1 AI SQL failure. Always `DESCRIBE`.)
3. Compare styles. Steal anything better; note anything worse.

This is the real skill: AI drafts fast, you verify with grain, row counts and checks.
[docs/ai-at-work.md](../../docs/ai-at-work.md) is the full playbook for doing this with Copilot
and enterprise Claude at work.

## Reflection (write in `modules/01_sql_foundations/NOTES.md`, then commit)

1. For ex05, what would change if you used `RANK` instead of `ROW_NUMBER`? When would that be *better*?
2. In ex04, why is the join safe from fan-out? Write a query that would prove it.
3. Which exercise did you get wrong first, and what category was the mistake: grain, filter, NULL, or ordering?
   How far off was your row-count prediction, and what did that tell you?
4. In ex09, what did you try first and why did it differ? Name one number at work you could
   reconcile the same way (two sources, same grain, subtract).
5. Explain "grain" to a Power BI teammate in three sentences, using one of their reports as the example.
6. Write two interview questions you could now answer that you couldn't a week ago, with the shape of your answer.
7. One thing from this module you'll use at work this week.
