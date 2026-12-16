-- ex05 — Each team's leading passer
--
-- Task: for each team, the player with the most REGULAR SEASON passing yards for that team.
-- Table: player_stats
-- Columns: team, player_display_name, passing_yards  (season total for that player on that team)
-- Order: most yards first; break ties by team ascending.
--
-- Approach: a CTE that totals yards per team+player, then a window function to rank within
-- each team, then keep rank 1. (DuckDB/Snowflake also offer QUALIFY — try it after you pass.)
-- Grain check: one row = one team.

-- YOUR QUERY BELOW

