-- Each rep's share of merchants signed at week 8, for coaching conversations
SELECT r.rep, r.wave, count(*) AS merchants, round(avg((s.stage = 'Signed')::INT), 3) AS share_signed_week8
FROM weekly_status s JOIN merchants m USING (merchant) JOIN reps r USING (rep)
WHERE s.week = 8
GROUP BY r.rep, r.wave
ORDER BY share_signed_week8, r.rep;
