# Analysis QA checklist

Run this before any number leaves your hands. It is the difference between "I ran a query"
and "I know this is right." From Module 07 on, every analytical exercise is only DONE when
this checklist is filled in for it (copy the template at the bottom into the module's
`NOTES.md`). Earlier modules introduce the pieces one at a time.

Each item has a *question*, *why it matters at work*, and *how to do it here*.

## 1. Frame it before you query

- **What is the question, in one sentence, and who will act on the answer?**
  Half of wrong analyses answer a slightly different question than the one asked.
- **What is the grain of the result?** One row = one ___. Say it before writing SQL.
- **What are the definitions?** "Passing yards" excludes sacks. "Game" may or may not include
  playoffs. Write the definition down; your stakeholder's may differ.

## 2. Know your data

- **Profile the inputs**: row count, distinct keys, NULL rates, min/max dates. (Module 01 ex07.)
- **Check uniqueness of join keys** so you don't fan out. (Module 01 ex04.)
- **Check coverage**: are all 32 teams / 18 weeks / both seasons present? A missing week
  silently lowers every average.

## 3. Reconcile to something you trust

- **A known total.** Sum your result back up and compare to a published or independent total
  (team passing yards from plays vs. the stats table, Module 01 ex09; your fact table vs. the
  source file's row count, Module 05).
- **A second method.** Compute the headline number a different way (different table, different
  tool: SQL vs. Polars). Agreement is evidence; disagreement is a lead.
- **A published figure.** nflverse, Pro Football Reference and ESPN publish team EPA/play,
  yards, records. Match at least one before you trust your pipeline's version.
- **If it doesn't reconcile, you are not done.** Find the cause (definition, filter, NULLs, a
  join) and write it down. "Close enough" is how a 2% error becomes a habit.

## 4. Sanity bounds and direction

- **Can the value exist?** Rates between 0 and 1; no negative counts; no 25 targets for a
  player who didn't play.
- **Is the magnitude plausible?** A team averages ~65 plays a game and ~17 games. If your plays
  per team is 300 or 3,000, something's wrong.
- **Does the direction make sense?** Good offenses should have positive EPA/play. If the
  league's best offense is at the bottom, a sign flipped or a join matched the wrong team.
- **Spot-check 3 rows by hand** against the raw data. Pick one normal, one extreme, one edge
  case (bye week, traded player, tie game).

## 5. Statistics: is it signal or noise?

- **How big is the sample?** 17 games is small. 50 pass attempts is tiny. State the n next to
  every rate.
- **What's the uncertainty?** Give an interval (bootstrap or standard error), not just a point
  estimate. "0.52 (0.47–0.57)" tells the truth; "0.52" lies by omission. (Module 07.)
- **How many comparisons did you make?** If you tested 32 teams, about 1–2 will look
  "significant" at p < 0.05 by chance. Say so, or correct for it.
- **Is this correlation, or did you establish cause?** List the plausible confounders
  (game script, opponent quality, injuries). Check for Simpson's paradox when groups differ
  in size.
- **Would a regression-to-the-mean story explain it?** Extreme first-half numbers usually
  come back toward average. (Module 07, 08.)

## 6. Sensitivity

- **Change one assumption and rerun.** A threshold (min 100 attempts → 150), a filter (drop
  Week 18), a definition (PPR → half-PPR). If the conclusion flips, say that *is* the finding.
- **Drop the biggest contributor.** If one game or one player drives the whole result, report
  that rather than the aggregate.

## 7. Communicate honestly

- **Lead with the answer, then the caveats** that would change the decision.
- **Say what you'd need to be sure**: more data, a different source, a controlled comparison.
- **Keep the reconciliation query** next to the analysis query in the repo. The next person
  (or you in six months) will thank you.

## 8. If AI helped

- **Did it use columns that exist?** `DESCRIBE` the table and check every column it referenced.
- **Did you run it, and did the result reconcile (section 3)?** AI output is a draft, not a result.
- **Could you explain every line?** If not, you can't defend the number. Ask it to explain,
  then verify the explanation against the docs.

---

## Template (paste into `modules/NN_*/NOTES.md` per exercise)

```markdown
### exNN — <title>
- Question (one sentence):
- Grain of result:
- Definitions used:
- Reconciled against: <what> → <matched / off by X because ...>
- Sanity: bounds ok? direction ok? 3 spot-checks:
- Sample size / uncertainty:
- Comparisons made / confounders considered:
- Sensitivity tried: <what changed> → <conclusion held / flipped>
- Caveats a stakeholder needs:
- AI used? what did you verify:
```
