-- ex09 — Reconcile two sources: your first double-check
--
-- player_stats is DERIVED from play-by-play. So team passing yards computed from pbp must equal
-- team passing yards summed from player_stats. If they don't, either your query or the data is
-- wrong, and you need to know which before anyone sees the number. This is the habit that
-- separates "I ran a query" from "I know this is right". (See docs/analysis-qa.md, section 3.)
--
-- Task: for each team, REGULAR SEASON passing yards computed two ways, and the difference.
-- Tables: pbp (one row per play), player_stats (one row per player-game)
-- Columns: team, pbp_passing_yards, stats_passing_yards, diff      (diff = pbp minus stats)
-- Order: team ascending.
--
-- Approach: one CTE per source, each at team grain, then join them on team.
-- Choose the pbp column carefully: DESCRIBE pbp and look at every column with 'pass' or
-- 'yards' in its name. The official definition of passing yards matters here.
-- Grain check: one row = one team, 32 rows. If any diff is not 0, you are not done: find out why.
-- When it passes, write two sentences in NOTES.md: what you tried first, and why it differed.

-- YOUR QUERY BELOW

