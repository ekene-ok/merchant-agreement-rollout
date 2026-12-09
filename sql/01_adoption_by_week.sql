-- Share of merchants, and of annual merchant volume (GMV), on the new agreement each week, by training wave
SELECT s.week, r.wave,
       round(avg((s.stage = 'Signed')::INT), 4)                                        AS share_signed,
       round(sum(CASE WHEN s.stage = 'Signed' THEN m.annual_gmv END) / sum(m.annual_gmv), 4) AS share_of_gmv_signed
FROM weekly_status s JOIN merchants m USING (merchant) JOIN reps r USING (rep)
GROUP BY s.week, r.wave
ORDER BY s.week, r.wave;
