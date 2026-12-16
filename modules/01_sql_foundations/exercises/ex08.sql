-- ex08 — PPR fantasy WR leaderboard
--
-- Task: the top 12 wide receivers (position = 'WR') by total REGULAR SEASON PPR fantasy points.
-- Table: player_stats
-- Columns:
--   player_display_name
--   games          number of games the player appears in (rows)
--   total_ppr      sum of fantasy_points_ppr, rounded to 1 decimal
--   ppr_per_game   total points divided by games, rounded to 2 decimals
-- Order: total_ppr descending, then player_display_name ascending. Exactly 12 rows.
-- (There IS a tie near the cutoff. Without the tie-breaker your 12th row is a coin flip. That's the lesson.)
--
-- Careful: round the total, and round the per-game figure, independently.

-- YOUR QUERY BELOW

