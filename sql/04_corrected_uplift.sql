WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week,
           SUM(w.weekly_units) AS units
    FROM weekly_demand w
    JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
diwali AS (
    SELECT DISTINCT week_no FROM calendar
    WHERE festival_label = 'Diwali' AND week_start LIKE '2024%'
),
base AS (
    SELECT wk.category, AVG(wk.units) AS base_units
    FROM wk CROSS JOIN diwali d
    WHERE wk.week_no BETWEEN d.week_no - 12 AND d.week_no - 1
      AND wk.is_festive_week = 0
    GROUP BY wk.category
)
SELECT w.category, ROUND(w.units, 0) AS diwali_week_units,
       ROUND(b.base_units, 0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
JOIN diwali d ON w.week_no = d.week_no
JOIN base b ON w.category = b.category
ORDER BY w.category
