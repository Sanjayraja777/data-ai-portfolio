-- A row can represent many people. All measures use the player weight.
CREATE VIEW outcomes AS
SELECT arm, SUM(players) AS assigned,
       SUM(players*d1) AS returned_d1, SUM(players*d7) AS returned_d7,
       SUM(players*d1*d7) AS returned_both,
       SUM(players*(1-d1)*d7) AS only_d7,
       SUM(rounds*players) AS total_rounds, MAX(rounds) AS largest
FROM frequency GROUP BY arm;

-- Collapse equal values before ranking. This gives the exact two middle
-- positions for even populations without materializing individual players.
CREATE VIEW engagement AS
WITH distribution AS (
  SELECT arm, rounds, SUM(players) AS n FROM frequency GROUP BY arm, rounds
), ranked AS (
  SELECT *, SUM(n) OVER (PARTITION BY arm ORDER BY rounds) AS through_n,
            SUM(n) OVER (PARTITION BY arm) AS total
  FROM distribution
), middles AS (
  SELECT arm, MAX(CASE WHEN through_n-n < (total+1)/2
                       AND through_n >= (total+1)/2 THEN rounds END) AS lo,
              MAX(CASE WHEN through_n-n < (total+2)/2
                       AND through_n >= (total+2)/2 THEN rounds END) AS hi
  FROM ranked GROUP BY arm
)
SELECT arm, assigned, 1.0*total_rounds/assigned AS mean_rounds,
       (lo+hi)/2.0 AS median_rounds, largest AS max_rounds,
       1.0*(total_rounds-largest)/(assigned-1) AS mean_drop_one_max
FROM middles JOIN outcomes USING (arm);
