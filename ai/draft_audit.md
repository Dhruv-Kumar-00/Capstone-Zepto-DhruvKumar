## **D2. Audit of the draft query**

**Files used**

* Draft query (run on raw tables): sql/03\_draft\_uplift.sql  
* Proof checks: sql/05\_audit\_checks.sql  
* Corrected query (run on weekly\_demand): sql/04\_corrected\_uplift.sql

### **Defects found and fixed**

| \# | Defect | Proof | Fix |
| :---- | ----- | ----- | ----- |
| 1 | Wrong Diwali week (week 95 used) | Week 95 is "Diwali run-up"; week 96 is "Diwali" | Select the 2024 week labelled "Diwali" |
| 2 | Festive weeks left in the baseline | 4 festive weeks lie within weeks 83 to 94 | Use only non-festive weeks among the 12 before week 96 |
| 3 | sku\_id not cleaned, so the join drops rows | 2,149 raw rows do not match sku\_master | Use cleaned IDs |
| 4 | Duplicate rows counted twice | 50 exact duplicate raw rows | Remove duplicates |
| 5 | Entry errors included | 12 values above 1,000 overall; 1 in weeks 83 to 96 | Set them blank |
| 6 | Blank days lower the weekly total | 18 blank values in weeks 84 to 96 | Use weekly\_units (7 x average of recorded days) |

The counts for defects 3 and 4 cover the whole raw table.

### **Uplift for Diwali 2024, before and after**

| Category | Draft uplift (before) | Corrected uplift (after) |
| :---- | :---- | :---- |
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

### **Why the values differ**

The corrected values differ mainly because the draft measured the Diwali run-up week instead of Diwali week and left festive weeks in its baseline. Uncleaned data (unmatched IDs, duplicates, an entry error and blank days) also distorted its totals.

