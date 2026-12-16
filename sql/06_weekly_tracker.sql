-- Weekly worked-list tracker: for each rep and week, how many open merchants moved a stage (worked),
-- how many did not (not worked), and the most common concern among those that did not move
WITH s AS (
    SELECT week, merchant, stage, lag(stage) OVER (PARTITION BY merchant ORDER BY week) AS prev
    FROM weekly_status
),
open_list AS (
    SELECT s.week, m.rep, r.wave, m.main_concern, (s.stage <> s.prev)::INT AS worked
    FROM s JOIN merchants m USING (merchant) JOIN reps r USING (rep)
    WHERE s.prev IS NOT NULL AND s.prev NOT IN ('Not sent', 'Signed')
),
reasons AS (
    SELECT week, rep, main_concern, count(*) AS n,
           row_number() OVER (PARTITION BY week, rep ORDER BY count(*) DESC, main_concern) AS rk
    FROM open_list WHERE worked = 0
    GROUP BY week, rep, main_concern
)
SELECT o.week, o.rep, o.wave, count(*) AS open_merchants, sum(o.worked) AS worked, count(*) - sum(o.worked) AS not_worked,
       round(avg(o.worked), 3) AS share_worked, any_value(r.main_concern) AS top_reason_not_worked
FROM open_list o LEFT JOIN reasons r ON r.week = o.week AND r.rep = o.rep AND r.rk = 1
GROUP BY o.week, o.rep, o.wave
ORDER BY o.week, o.rep;
