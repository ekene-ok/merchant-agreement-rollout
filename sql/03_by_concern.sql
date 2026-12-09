-- Unsigned merchant volume at week 12 by main concern: where enablement should focus next
SELECT m.main_concern,
       count(*) FILTER (WHERE s.stage <> 'Signed')                                 AS unsigned_merchants,
       round(sum(m.annual_gmv) FILTER (WHERE s.stage <> 'Signed'))                 AS unsigned_gmv,
       round(sum(m.annual_gmv) FILTER (WHERE s.stage <> 'Signed')
             / sum(sum(m.annual_gmv) FILTER (WHERE s.stage <> 'Signed')) OVER (), 3) AS share_of_unsigned_gmv,
       round(avg((s.stage = 'Signed')::INT), 3)                                     AS share_signed
FROM weekly_status s JOIN merchants m USING (merchant)
WHERE s.week = 12
GROUP BY m.main_concern
ORDER BY unsigned_gmv DESC;
