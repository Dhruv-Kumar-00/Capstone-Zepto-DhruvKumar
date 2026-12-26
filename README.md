# Capstone-Zepto-DhruvKumar

## A1. Clean

Script: `clean_data.py`. Output file: `data/clean_daily_sales.csv`.

```
A1 results
Rule 1 before: rows=30374, distinct sku_id=96
Rule 1 after: rows=30324, distinct sku_id=96
Rule 2 before: rows=30324, distinct sku_id=96
Rule 2 after: rows=30324, distinct sku_id=33
Rule 3 before: rows=30324, distinct sku_id=33
Rule 3 after: rows=30324, distinct sku_id=33
Rule 4 before: rows=30324, distinct sku_id=33
Rule 4 after: rows=30324, distinct sku_id=33
Rule 5 before: rows=30324, distinct sku_id=33
Rule 5 after: rows=30324, distinct sku_id=33
```

## A2. Weekly table in SQL

Query: `sql/01_weekly_demand.sql`. Output file: `data/weekly_demand.csv`.

The table has one row per SKU per week, with 4,332 rows in total. SKU031, SKU032 and SKU033 have 4 weeks each.

## A3. Data-quality log

| A1 rule | Rows affected | Check that proves the fix |
|---|---|---|
| 1. Drop exact duplicates | 50 removed (30,374 to 30,324) | Repeated SKU and date rows: 0 |
| 2. Clean `sku_id` | 2,143 | Distinct SKU IDs fell from 96 to 33 |
| 3. Price text to `price_inr` | 30,324 converted | `price_inr` type is `int64` (whole number) |
| 4. Units above 1,000 set blank | 12 | Highest `units_sold` is now 384 |
| 5. Keep blanks blank | 254 blank in total (242 already blank + 12 from rule 4) | Blank count is 254; none were filled |

**Do I need the `units_sold` column?** Yes. It is the demand we are forecasting.

**What does a blank mean?** The sales figure is unknown: it was not recorded, or it was an entry error that we removed. It does not mean zero sales.

**Would filling it invent information?** Yes. Any filled number, including 0 or an average, would be a sale we never observed. We leave it blank, and weekly demand (R1) uses the average of the recorded days.
