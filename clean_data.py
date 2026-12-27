import pandas as pd

df = pd.read_csv("data/raw_daily_sales.csv")

def counts(label):
    """Print row count and distinct sku_id count."""
    print(f"{label}: rows={len(df)}, distinct sku_id={df['sku_id'].nunique()}")

print("A1 results")

# Rule 1: drop exact duplicate rows
counts("Rule 1 before")
df = df.drop_duplicates()
counts("Rule 1 after")

# Rule 2: strip spaces and make sku_id uppercase
counts("Rule 2 before")
df["sku_id"] = df["sku_id"].str.strip().str.upper()
counts("Rule 2 after")

# Rule 3: turn price text into a whole number
counts("Rule 3 before")
df["price_inr"] = (df["selling_price"].astype(str)
                   .str.replace(r"Rs\.|₹|\s", "", regex=True)
                   .astype(int))
counts("Rule 3 after")

# Rule 4: units above 1,000 are entry errors, so make them blank
counts("Rule 4 before")
df["units_sold"] = df["units_sold"].mask(df["units_sold"] > 1000)
counts("Rule 4 after")

# Rule 5: blanks stay blank (we do NOT fill them with 0)
counts("Rule 5 before")
counts("Rule 5 after")

df[["sale_date", "sku_id", "units_sold", "price_inr"]].to_csv(
    "data/clean_daily_sales.csv", index=False)
