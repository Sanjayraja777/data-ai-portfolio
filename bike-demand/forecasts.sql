-- Forecast every observed hour at the start of its calendar day.
-- Match on dates. Seven rows, or even 168 rows, need not be seven days.
CREATE INDEX idx_hour_date ON rentals(hr, dteday);
CREATE VIEW history AS
SELECT t.dteday AS day, t.hr AS hour, t.workingday AS work, t.cnt AS actual,
       MAX(CASE WHEN h.dteday=date(t.dteday,'-7 days') THEN h.cnt END) AS prior_week,
       MEDIAN(CASE WHEN h.weekday=t.weekday THEN h.cnt END) AS weekday_median,
       MEDIAN(CASE WHEN h.workingday=t.workingday THEN h.cnt END) AS type_median,
       SUM(CASE WHEN h.workingday=t.workingday THEN 1 ELSE 0 END) AS type_samples,
       MAX(h.dteday) AS latest_input
FROM rentals t
LEFT JOIN rentals h ON h.hr=t.hr
 AND h.dteday BETWEEN date(t.dteday,'-28 days') AND date(t.dteday,'-1 day')
WHERE t.dteday >= '2012-01-01'
GROUP BY t.dteday,t.hr,t.workingday,t.cnt;

-- Give all candidates the same hours. Document substitutions explicitly.
CREATE TABLE scored AS
SELECT day, hour, work, actual, latest_input, type_samples,
       CASE WHEN day < '2012-07-01' THEN 'validation' ELSE 'test' END AS period,
       CASE WHEN prior_week IS NULL THEN 1 ELSE 0 END AS fallback,
       COALESCE(prior_week,weekday_median,type_median) AS last_week,
       COALESCE(weekday_median,type_median) AS four_weeks,
       COALESCE(type_median,weekday_median) AS day_type
FROM history ORDER BY day, hour;

CREATE VIEW predictions AS
SELECT day, hour, period, actual, 'last_week' AS method, last_week AS forecast FROM scored
UNION ALL SELECT day, hour, period, actual, 'four_weeks', four_weeks FROM scored
UNION ALL SELECT day, hour, period, actual, 'day_type', day_type FROM scored;

CREATE VIEW scorecard AS
WITH totals AS (
  SELECT period, method, COUNT(*) AS hours, SUM(actual) AS rentals,
         AVG(ABS(forecast-actual)) AS mae,
         SUM(ABS(forecast-actual))*1.0/SUM(actual) AS wape,
         AVG(forecast-actual) AS bias
  FROM predictions GROUP BY period,method
)
SELECT *, ROW_NUMBER() OVER (PARTITION BY period ORDER BY mae,method) AS mae_rank
FROM totals;
