-- Signed by week 12, by what the new pricing does to the merchant's fee and by size
SELECT m.tier, m.fee_change_pts, count(*) AS merchants, round(avg((s.stage = 'Signed')::INT), 3) AS share_signed
FROM weekly_status s JOIN merchants m USING (merchant)
WHERE s.week = 12
GROUP BY m.tier, m.fee_change_pts
ORDER BY m.tier, m.fee_change_pts;
