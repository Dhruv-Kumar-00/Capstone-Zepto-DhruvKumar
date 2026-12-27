%%writefile sql/03_cold_start.sql
-- E3(a): SKUs with fewer than 4 non-festive weeks in weeks 133 to 144
SELECT s.sku_id, s.sku_name,
       COUNT(w.week_no) AS n_non_festive_weeks
FROM sku_master AS s
LEFT JOIN weekly_demand AS w
    ON w.sku_id = s.sku_id
   AND w.week_no BETWEEN 133 AND 144
   AND w.is_festive_week = 0
GROUP BY s.sku_id, s.sku_name
HAVING COUNT(w.week_no) < 4
ORDER BY s.sku_id;