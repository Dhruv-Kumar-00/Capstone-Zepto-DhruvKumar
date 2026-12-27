# Capstone-Zepto-DhruvKumar

## Run order

Needs Python 3 with pandas and NumPy. Run from the repository root.

```
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python run_sql.py sql/02_rank_forecast.sql
python backtest.py
python run_sql.py sql/03_cold_start.sql
python cold_start.py
python run_sql.py sql/04_draft_uplift.sql outputs/draft_uplift.csv
python run_sql.py sql/05_corrected_uplift.sql outputs/corrected_uplift.csv
python run_sql.py sql/06_audit_checks.sql
```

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
| **Total** | | | **87,707** | **INR 34,970,763** |

The totals cover the 30 qualifying SKUs.

**Cold-start SKUs left out** (launched 2025-09-08, fewer than 4 non-festive weeks of history; handled in E3):

| SKU | Name | Category |
|---|---|---|
| SKU031 | Dark Chocolate Gift Box | Sweets |
| SKU032 | Sugar-Free Mithai Box | Sweets |
| SKU033 | Eco Clay Diya Set | Diyas & Decor |

## B3. Top 3 SKUs per category

Query: `sql/02_rank_forecast.sql`. Forecast weeks 145 to 148. Share is of the category's total forecast value for qualifying SKUs.

| Category | Rank | SKU | Name | 4-week value (INR) | Share of category |
|---|---|---|---|---|---|
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 1,009,205 | 30.5% |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 860,389 | 26.0% |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 760,681 | 23.0% |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 1,070,670 | 37.1% |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 878,183 | 30.4% |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 363,876 | 12.6% |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1,938,768 | 24.5% |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1,894,293 | 23.9% |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1,609,152 | 20.3% |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 1,119,986 | 36.6% |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 591,581 | 19.4% |
| Snacks | 3 | SKU018 | Chakli 250g | 475,725 | 15.6% |
| Staples | 1 | SKU029 | Sugar 1kg | 3,449,487 | 28.4% |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 2,982,038 | 24.6% |
| Staples | 3 | SKU030 | Ghee 500ml | 2,794,611 | 23.0% |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 1,582,579 | 27.9% |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 1,273,620 | 22.5% |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1,254,076 | 22.1% |

## C1. Backtest

Script: `backtest.py`. Output file: `outputs/backtest.csv`.

| Origin | History ends | Weeks forecast | Rows |
|---|---|---|---|
| 94 | 2024-10-20 | 95 to 98 | 120 |
| 113 | 2025-03-02 | 114 to 117 | 120 |
| 134 | 2025-07-27 | 135 to 138 | 120 |

Each row has the actual `weekly_units`, the forecast, a no-uplift forecast (baseline alone) and the APE of both.

```
C1 results
Rows: 360
origin
94     120
113    120
134    120
Missing actuals: 0
```

## C2. Accuracy tables

Script: `backtest.py`. MAPE is the mean APE in percent; lower is better.

**Overall**

| Forecast | MAPE | Rows |
|---|---|---|
| Model | 8.8% | 360 |
| No uplift (baseline only) | 16.2% | 360 |

Overall, applying festive multipliers cuts the error from 16.2% to 8.8% compared with using the baseline alone.

**Festive and non-festive weeks**

| Week type | Model MAPE | No-uplift MAPE | Rows |
|---|---|---|---|
| Festive | 10.4% | 28.2% | 150 |
| Non-festive | 7.7% | 7.7% | 210 |

The improvement comes entirely from festive weeks, where the error falls from 28.2% to 10.4%, although festive weeks are still harder to forecast than non-festive ones.

**By category**

| Category | Model MAPE | No-uplift MAPE | Rows |
|---|---|---|---|
| Beverages | 7.9% | 11.1% | 60 |
| Diyas & Decor | 10.1% | 20.1% | 60 |
| Dry Fruits | 10.1% | 18.6% | 60 |
| Snacks | 8.7% | 16.3% | 60 |
| Staples | 8.2% | 9.2% | 60 |
| Sweets | 7.9% | 22.1% | 60 |

The model beats the no-uplift forecast in every category, with the biggest gain in Sweets (22.1% to 7.9%) and the smallest in Staples (9.2% to 8.2%).

## C3. Accuracy band

Script: `backtest.py`. Relative error e = (actual − forecast) ÷ forecast over 360 rows. s is the sample standard deviation.

- μ = 0.0192
- s = 0.1115
- Band: forecast × 0.8007 to forecast × 1.2377

| Measure | Result | Empirical rule |
|---|---|---|
| e values within μ ± 1 s | 66.9% | 68% |
| e values within μ ± 2 s | 96.9% | 95% |
| Backtest actuals inside the band | 96.7% | about 95% |

**Verdict:** the band is a reasonable guide for ordering, since 96.7% of backtest actuals fall inside it, close to the expected 95%.

Assumption: future forecast errors will behave like the backtest errors. The band was calculated and checked on the same 360 rows, so its coverage on new weeks may be lower.

`lower_units` and `upper_units` were added to `outputs/forecast_next4w.csv`. No origin uses data after itself: forecasts at origins 94, 113 and 134 are unchanged when all later data is removed.

## D1. Prompt

File: `ai/prompt_library.md` (section D1).

A Task / Context / Constraints / Format prompt for the multiplier step (R2, R3, R4). It lists column names and types and the exact rules, restricts the assistant to the listed columns, asks it to list assumptions instead of guessing, and sets the output format.

## D2. Audit of the draft

Files: `ai/draft_audit.md`, `sql/04_draft_uplift.sql`, `sql/05_corrected_uplift.sql`, `sql/06_audit_checks.sql`.

| # | Defect in the draft | Proof |
|---|---|---|
| 1 | Used week 95 as Diwali week | Week 95 is "Diwali run-up"; week 96 is "Diwali" |
| 2 | Festive weeks left in the baseline | 4 festive weeks within weeks 83 to 94 |
| 3 | `sku_id` not cleaned | 2,149 raw rows do not match `sku_master` |
| 4 | Duplicate rows not removed | 50 exact duplicate rows |
| 5 | Entry errors not removed | 12 values above 1,000 overall; 1 in weeks 83 to 96 |
| 6 | Blank days lower weekly totals | 18 blank values in weeks 84 to 96 |

**Uplift for Diwali 2024**

| Category | Draft uplift | Corrected uplift |
|---|---|---|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The corrected values differ mainly because the draft measured the Diwali run-up week instead of Diwali week and left festive weeks in its baseline. Uncleaned data also distorted its totals.

## D3. Library entry

File: `ai/prompt_library.md` (section D3).

A reusable entry named "Festive uplift by category", with Name, Use When, Inputs, Prompt, Check Before Sending and Last Updated. The checklist has one check for each of the six defects in D2.

## E1. Decision memo

File: `docs/decision_memo.md` (at most 300 words, to the category lead).

- **Forecast (30 SKUs, 6 October to 2 November 2025):** 87,707 units, worth INR 34,970,763.
- **Peak:** Diwali week, starting 20 October, with 29,852 units.
- **Top five SKUs by value:** Sugar 1kg, Sunflower Oil 1L, Ghee 500ml, Almonds 500g and Cashews 500g.
- **Cold-start SKUs:** INR 4,043,766, shown separately.
- **Recommendation:** by 8 October 2025, the supply planner orders the top five to the upper band for the weeks of 13 and 20 October and to the forecast for 27 October. The other 25 SKUs are ordered to the forecast and reviewed weekly.

## E2. Model card

### What is forecast
Weekly units and INR value per SKU for 30 qualifying SKUs, weeks 145 to 148 (6 October to 2 November 2025).

### Data
Synthetic daily sales for 33 SKUs, 2 January 2023 to 5 October 2025 (144 weeks).

### Method
1. Clean the daily data.
2. Weekly units = 7 × average of recorded days.
3. Baseline = mean of non-festive weeks in the previous 12 (at least 4).
4. Multiplier = mean festive ratio by category and festival.
5. Forecast = baseline for week 145 × multiplier (1 if no festival).

### Accuracy
From 360 backtest rows:
- MAPE: 8.8% (no-uplift forecast: 16.2%).
- Festive weeks: 10.4%. Non-festive weeks: 7.7%.
- Relative error: μ = 0.0192, s = 0.1115.
- Band: forecast × 0.8007 to forecast × 1.2377, containing 96.7% of backtest actuals.

### Drift risks
Check weekly using the latest 4 weeks of actuals. Re-fit if a threshold is crossed. Thresholds are assumptions.

| Risk | Metric to watch | Re-fit threshold |
|---|---|---|
| Demand patterns change | Average APE | Above 13.2% (1.5 × 8.8%) |
| Forecast starts leaning low or high | Average relative error e | Above +0.10 or below −0.10 |
| Errors become more spread out | Share of actuals inside the band | Below 90% |

### Limitations
1. The data is synthetic, so accuracy on real sales is unknown.
2. Each festival has only two or three past occurrences.
3. One baseline is used for all four weeks, so growth within them is ignored.

The 3 cold-start SKUs are not covered by this method or its accuracy figures.

## E3. Cold-start extension

Files: `sql/03_cold_start.sql`, `cold_start.py`, `outputs/forecast_cold_start.csv`.

**(a) SKUs with fewer than 4 non-festive weeks in weeks 133 to 144**

| SKU | Name | Non-festive weeks |
|---|---|---|
| SKU031 | Dark Chocolate Gift Box | 2 |
| SKU032 | Sugar-Free Mithai Box | 2 |
| SKU033 | Eco Clay Diya Set | 2 |

**(b) Forecast units, weeks 145 to 148**

| SKU | 145 | 146 | 147 | 148 | 4-week value (INR) |
|---|---|---|---|---|---|
| SKU031 | 613 | 1,002 | 1,499 | 435 | 2,218,611 |
| SKU032 | 506 | 827 | 1,236 | 359 | 1,405,087 |
| SKU033 | 305 | 721 | 1,020 | 225 | 420,069 |

Total: 8,748 units, INR 4,043,766.

**(c) Navratri reality check**

| SKU | Week | Predicted | Actual | APE |
|---|---|---|---|---|
| SKU031 | 143 | 765 | 886 | 13.7% |
| SKU031 | 144 | 765 | 718 | 6.5% |
| SKU032 | 143 | 631 | 804 | 21.6% |
| SKU032 | 144 | 631 | 791 | 20.3% |
| SKU033 | 143 | 337 | 409 | 17.5% |
| SKU033 | 144 | 337 | 370 | 8.8% |

Mean APE is 14.7%, higher than the 10.4% for festive weeks in the backtest, and 5 of 6 weeks were under-predicted. The check is not fully independent, because the multipliers already include weeks 143 and 144 for the 30 main SKUs.

**(d) Intervals for the weekly baseline (units)**

| SKU | n | Baseline | Sample SD | Lower | Upper |
|---|---|---|---|---|---|
| SKU031 | 2 | 613.0 | 59.40 | 530.7 | 695.3 |
| SKU032 | 2 | 505.5 | 84.15 | 388.9 | 622.1 |
| SKU033 | 2 | 304.5 | 43.13 | 244.7 | 364.3 |

**How far to trust them:** Trust these three forecasts much less than those for the 30 main SKUs. Each baseline uses only n = 2 non-festive weeks. In the Navratri check, average APE was 14.7% and five of six weeks were under-predicted, although the multipliers already used those weeks' main-SKU sales. With n = 2, a t-multiplier (12.71, not 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic. Order cautiously and review weekly.

## Repository structure

```
.
├── README.md
├── AI_LOG.md
├── generate_data.py
├── run_sql.py
├── clean_data.py
├── forecast.py
├── backtest.py
├── cold_start.py
├── ai/
│   ├── draft_audit.md
│   └── prompt_library.md
├── data/
│   ├── calendar.csv
│   ├── clean_daily_sales.csv
│   ├── raw_daily_sales.csv
│   ├── sku_master.csv
│   └── weekly_demand.csv
├── docs/
│   └── decision_memo.md
├── outputs/
│   ├── backtest.csv
│   ├── corrected_uplift.csv
│   ├── draft_uplift.csv
│   ├── forecast_cold_start.csv
│   └── forecast_next4w.csv
└── sql/
    ├── 01_weekly_demand.sql
    ├── 02_rank_forecast.sql
    ├── 03_cold_start.sql
    ├── 04_draft_uplift.sql
    ├── 05_corrected_uplift.sql
    └── 06_audit_checks.sql
```
