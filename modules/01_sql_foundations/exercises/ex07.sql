-- ex07 — Profile the play-by-play table
--
-- Task: one row that describes the whole pbp table:
--   plays                 total number of rows
--   games                 number of distinct game_id values
--   null_epa_plays        rows where epa IS NULL
--   null_play_type_plays  rows where play_type IS NULL
-- Table: pbp. No WHERE clause this time: profile everything, including the postseason.
-- Columns, in this order: plays, games, null_epa_plays, null_play_type_plays
--
-- Try two ways: CASE WHEN inside SUM, and COUNT(*) FILTER (WHERE ...). Keep the one you prefer.
-- Then look at a few of the NULL play_type rows. What are they?

-- YOUR QUERY BELOW

