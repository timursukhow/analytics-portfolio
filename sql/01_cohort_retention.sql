-- D1 / D7 retention by install-date cohort.
-- Written for the SQLite demo DB.
-- PostgreSQL: replace the julianday() difference with
--   (DATE(s.session_start) - p.install_date) AS day_n
WITH activity AS (
    SELECT DISTINCT
        p.player_id,
        p.install_date AS cohort_date,
        CAST(julianday(DATE(s.session_start)) - julianday(p.install_date) AS INTEGER) AS day_n
    FROM players p
    JOIN sessions s ON s.player_id = p.player_id
)
SELECT
    cohort_date,
    COUNT(DISTINCT player_id) AS cohort_size,
    ROUND(1.0 * COUNT(DISTINCT CASE WHEN day_n = 1 THEN player_id END)
              / COUNT(DISTINCT player_id), 3) AS retention_d1,
    ROUND(1.0 * COUNT(DISTINCT CASE WHEN day_n = 7 THEN player_id END)
              / COUNT(DISTINCT player_id), 3) AS retention_d7
FROM activity
GROUP BY cohort_date
ORDER BY cohort_date;
