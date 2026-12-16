-- ex06 — Third-down conversion rate
--
-- Task: for each offense (posteam) in the REGULAR SEASON: number of third-down attempts and the
--       share converted, rounded to 3 decimals.
-- Table: pbp. Useful columns: third_down_converted, third_down_failed (each is 1 or 0 per play).
--   An "attempt" is a play where either of those is 1.
-- Columns: posteam, third_down_attempts, conversion_rate
-- Filter: ignore rows where posteam is NULL (what are those rows?).
-- Order: best rate first; break ties by posteam ascending.
--
-- Grain check: one row = one offense.

-- YOUR QUERY BELOW

