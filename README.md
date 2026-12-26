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

## B1. Forecast functions

Script: `forecast.py` (functions `baseline`, `festive_multipliers`, `make_forecast`).

`make_forecast(144)` returns 120 rows: 30 qualifying SKUs for weeks 145 to 148. The 3 new SKUs do not qualify.

Assumption: if a festival has no past data for a category, its multiplier is 1.

```
B1 results
Rows: 120 | SKUs: 30
sku_id  week_no week_start festival_label  baseline_units  multiplier  forecast_units  price_inr     value_inr
SKU001      145 2025-10-06            NaN      286.729167    1.000000      286.729167        560 160568.333333
SKU001      146 2025-10-13  Diwali run-up      286.729167    1.635281      468.882875        560 262574.410135
SKU001      147 2025-10-20         Diwali      286.729167    2.446064      701.357949        560 392760.451357
SKU001      148 2025-10-27    Post-Diwali      286.729167    0.709482      203.429115        560 113920.304162
```

## B2. The forecast

Script: `forecast.py` (origin = week 144). Output file: `outputs/forecast_next4w.csv`.

| Week | Week start | Festival | Forecast units | Value (INR) |
|---|---|---|---|---|
| 145 | 2025-10-06 | None | 17,604 | INR 6,908,891 |
| 146 | 2025-10-13 | Diwali run-up | 23,751 | INR 9,592,995 |
| 147 | 2025-10-20 | Diwali | 29,852 | INR 12,222,899 |
| 148 | 2025-10-27 | Post-Diwali | 16,501 | INR 6,245,979 |
| **Total** | | | **87,708** | **INR 34,970,764** |

The totals cover the 30 qualifying SKUs.

**Cold-start SKUs left out** (launched 2025-09-08, fewer than 4 non-festive weeks of history; handled in E3):

| SKU | Name | Category |
|---|---|---|
| SKU031 | Dark Chocolate Gift Box | Sweets |
| SKU032 | Sugar-Free Mithai Box | Sweets |
| SKU033 | Eco Clay Diya Set | Diyas & Decor |
