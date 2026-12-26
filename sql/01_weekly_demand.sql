%%writefile sql/01_weekly_demand.sql
SELECT
    s.sku_id,
    c.week_no,
    c.week_start,
    c.is_festive_week,
    c.festival_label,
    7.0 * AVG(s.units_sold) AS weekly_units,
    s.price_inr
FROM clean_daily_sales AS s
JOIN calendar AS c
    ON s.sale_date = c.date
GROUP BY
    s.sku_id, c.week_no, c.week_start,
    c.is_festive_week, c.festival_label, s.price_inr
ORDER BY s.sku_id, c.week_no;