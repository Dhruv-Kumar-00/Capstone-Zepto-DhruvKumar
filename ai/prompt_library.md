## **Prompt library**

### **D1. Festive multiplier step (R2, R3, R4)**

#### **Task**

Write a Python (pandas) function festive\_multipliers(origin) that returns the festive sales multiplier for each (category, festival\_label) pair.

#### **Context**

All data is synthetic. There are two pandas DataFrames.

**weekly** (one row per SKU per week):

| Column |  Type |             Meaning |
| :---- | :---- | :---- |
| sku\_id | string  | product ID |
| week\_no | integer | week number, starting at 1 |
| week\_start | string (YYYY-MM-DD) | Monday of the week |
| is\_festive\_week | integer (0 or 1\) | 1 means festive |
| festival\_label | string, NaN if not festive | festival name |
| weekly\_units | float | 7 x mean of non-blank daily units (already calculated) |
| price\_inr | integer | selling price in INR |

**sku** (one row per SKU):

| Column | Type |  Meaning |
| :---- | :---- | :---- |
| sku\_id | string | product ID |
| sku\_name | string | product name |
| category | string | product category |
| launch\_date | string (YYYY-MM-DD) | launch date |

#### **Constraints**

1. Baseline (R2): for a SKU and week W, take the mean weekly\_units of its non-festive weeks (is\_festive\_week \= 0\) among weeks W-12 to W-1.  
2. A SKU has a baseline for week W only if there are at least 4 such weeks. Otherwise leave it out for that week. Do not fill in a value.  
3. Festive ratio (R3): for each festive week W, ratio \= weekly\_units of W / baseline for W. Each festive week has its own baseline.  
4. Multiplier (R4): the simple mean of all ratios for a (category, festival\_label) pair, over all qualifying SKUs and all festive weeks with that label and week\_no \<= origin.  
5. Use no data after the origin.  
6. Use only the columns listed above.  
7. List assumptions instead of guessing. If a rule is unclear or a case is not covered, say so.

#### **Format**

* One documented function, plus a helper baseline(week).  
* Return a DataFrame with columns: category, festival\_label, multiplier, n\_ratios (number of ratios averaged).  
* After the code, give a bullet list titled "Assumptions".

### **D3. Library entry**

**Name:** Festive uplift by category

**Use When:** You need to compare a festival week's sales with normal weeks, for each category, using only past data.

**Inputs:**

* {weekly\_table}: cleaned weekly sales table (sku\_id, week\_no, is\_festive\_week, festival\_label, weekly\_units)  
* {sku\_table}: product table (sku\_id, category)  
* {festival\_label}: festival to measure, for example Diwali  
* {origin}: last week of data that may be used  
* {window}: number of earlier weeks for the baseline (12)  
* {min\_weeks}: fewest non-festive weeks needed (4)

**Prompt:**

**Task:** Calculate the {festival\_label} uplift multiplier for each category.

**Context:** {weekly\_table} has one row per SKU per week. {sku\_table} gives each SKU's category. The data is synthetic.

**Constraints:**

1. For each SKU and festive week W, the baseline is the mean weekly\_units of non-festive weeks from W-{window} to W-1.  
2. Leave out a SKU for week W if it has fewer than {min\_weeks} such weeks.  
3. The ratio is weekly\_units of week W divided by its baseline.  
4. The multiplier is the mean ratio per category over all weeks labelled {festival\_label} with week\_no \<= {origin}.  
5. Select festival weeks by festival\_label, never by a typed week number.  
6. Use only the columns listed. List assumptions instead of guessing.

**Format:** Code, then a table with category, multiplier and number of ratios, then a list of assumptions.

