SELECT 'Duplicate raw rows' AS check_name,
       (SELECT COUNT(*) FROM raw_daily_sales)
     - (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_daily_sales)) AS result
UNION ALL
SELECT 'Rows lost by the join (bad sku_id)', COUNT(*) FROM raw_daily_sales
WHERE sku_id NOT IN (SELECT sku_id FROM sku_master)
UNION ALL
SELECT 'Entry errors over 1000, all weeks', COUNT(*) FROM raw_daily_sales
WHERE units_sold > 1000
UNION ALL
SELECT 'Entry errors over 1000, weeks 83 to 96', COUNT(*)
FROM raw_daily_sales d JOIN calendar c ON d.sale_date = c.date
WHERE d.units_sold > 1000 AND c.week_no BETWEEN 83 AND 96
UNION ALL
SELECT 'Blank units, weeks 84 to 96', COUNT(*)
FROM raw_daily_sales d JOIN calendar c ON d.sale_date = c.date
WHERE d.units_sold IS NULL AND c.week_no BETWEEN 84 AND 96
UNION ALL
SELECT 'Festive weeks inside draft baseline', COUNT(DISTINCT week_no)
FROM calendar WHERE week_no BETWEEN 83 AND 94 AND is_festive_week = 1
UNION ALL
SELECT DISTINCT 'Label of week ' || week_no, festival_label
FROM calendar WHERE week_no IN (95, 96)
