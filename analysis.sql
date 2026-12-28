-- SQLite syntax. Tables: sessions, events

-- 1. Funnel drop-off by step
WITH f AS (
  SELECT step_no, step_name, COUNT(DISTINCT session_id) AS users
  FROM events GROUP BY step_no, step_name
)
SELECT step_no, step_name, users,
       LAG(users) OVER (ORDER BY step_no) - users AS lost,
       ROUND(100.0 * (LAG(users) OVER (ORDER BY step_no) - users)
             / LAG(users) OVER (ORDER BY step_no), 1) AS drop_off_pct
FROM f ORDER BY step_no;

-- One row per session, reused below
DROP VIEW IF EXISTS session_summary;
CREATE VIEW session_summary AS
SELECT s.session_id, s.device, s.category,
       CAST(strftime('%H', s.session_start) AS INTEGER) AS hour,
       MAX(e.step_no) AS last_step
FROM sessions s JOIN events e ON e.session_id = s.session_id
GROUP BY s.session_id;

-- 2. Cart abandonment by device
SELECT device, SUM(last_step >= 2) AS carts, SUM(last_step = 6) AS purchases,
       ROUND(100.0 * (1 - 1.0 * SUM(last_step = 6) / SUM(last_step >= 2)), 1) AS abandonment_pct
FROM session_summary GROUP BY device ORDER BY abandonment_pct DESC;

-- 3. By product category
SELECT category, SUM(last_step >= 2) AS carts,
       ROUND(100.0 * (1 - 1.0 * SUM(last_step = 6) / SUM(last_step >= 2)), 1) AS abandonment_pct
FROM session_summary GROUP BY category ORDER BY abandonment_pct DESC;

-- 4. By time of day
SELECT CASE WHEN hour < 6 THEN '1. Night (00-05)'
            WHEN hour < 12 THEN '2. Morning (06-11)'
            WHEN hour < 18 THEN '3. Afternoon (12-17)'
            ELSE '4. Evening (18-23)' END AS time_of_day,
       SUM(last_step >= 2) AS carts,
       ROUND(100.0 * (1 - 1.0 * SUM(last_step = 6) / SUM(last_step >= 2)), 1) AS abandonment_pct
FROM session_summary GROUP BY time_of_day ORDER BY time_of_day;

-- 5. Highest drop-off step AFTER add to cart, per device
WITH f AS (
  SELECT s.device, e.step_no, e.step_name, COUNT(*) AS users
  FROM events e JOIN sessions s USING (session_id)
  GROUP BY s.device, e.step_no, e.step_name
), d AS (
  SELECT device, step_name, step_no,
         100.0 * (users - LEAD(users) OVER (PARTITION BY device ORDER BY step_no)) / users AS pct
  FROM f
), r AS (
  SELECT *, RANK() OVER (PARTITION BY device ORDER BY pct DESC) AS rnk
  FROM d WHERE step_no BETWEEN 2 AND 5
)
SELECT device, step_name AS users_leave_after, ROUND(pct, 1) AS drop_off_pct
FROM r WHERE rnk = 1;
