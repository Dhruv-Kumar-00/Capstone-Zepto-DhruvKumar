-- B3: top 3 SKUs per category by 4-week forecast value
WITH sku_value AS (
    SELECT s.category, f.sku_id, s.sku_name,
           SUM(f.value_inr) AS value_4w_inr
    FROM forecast_next4w AS f
    JOIN sku_master AS s ON f.sku_id = s.sku_id
    GROUP BY s.category, f.sku_id, s.sku_name
),
ranked AS (
    SELECT category, sku_id, sku_name, value_4w_inr,
           ROW_NUMBER() OVER (PARTITION BY category
                              ORDER BY value_4w_inr DESC) AS rank_in_category,
           SUM(value_4w_inr) OVER (PARTITION BY category) AS category_value_inr
    FROM sku_value
)
SELECT category, rank_in_category, sku_id, sku_name,
       ROUND(value_4w_inr) AS value_4w_inr,
       ROUND(100.0 * value_4w_inr / category_value_inr, 1) AS share_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;
