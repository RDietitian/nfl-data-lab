-- ex04 — Top receivers and their colleges
--
-- Task: the 15 players with the most REGULAR SEASON receiving yards, with their position and college.
-- Tables: player_stats (one row per player-game), players (one row per player)
-- Join key: player_stats.player_id = players.gsis_id
-- Columns: player_display_name, position, college_name, receiving_yards
--   (position and player_display_name come from player_stats; college_name from players;
--    receiving_yards is the season total)
-- Order: most yards first; break ties by player_display_name ascending. Exactly 15 rows.
--
-- Before you join, ask: which side is unique on the key? Will my SUM fan out?

-- YOUR QUERY BELOW

