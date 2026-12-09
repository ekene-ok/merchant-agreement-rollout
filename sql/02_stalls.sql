-- Merchants not yet signed at week 12: which stage they are stuck in and their main concern
SELECT m.main_concern, s.stage, count(*) AS merchants, round(sum(m.annual_gmv)) AS annual_gmv
FROM weekly_status s JOIN merchants m USING (merchant)
WHERE s.week = 12 AND s.stage <> 'Signed'
GROUP BY m.main_concern, s.stage
ORDER BY annual_gmv DESC;
