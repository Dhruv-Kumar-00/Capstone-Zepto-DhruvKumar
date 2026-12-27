"""E3: forecast, reality check and intervals for cold-start SKUs."""
import pandas as pd
from forecast import WEEKLY, SKU, CAL, festive_multipliers
from backtest import ape

# (b) own non-festive weeks in 133 to 144
past = WEEKLY[WEEKLY["week_no"].between(133, 144)
              & (WEEKLY["is_festive_week"] == 0)]
stats = (SKU[["sku_id", "category"]]
         .merge(past.groupby("sku_id")["weekly_units"]
                .agg(["count", "mean", "std"]),
                left_on="sku_id", right_index=True, how="left"))
cold = stats[stats["count"].fillna(0) < 4].rename(
    columns={"count": "n_weeks", "mean": "baseline_units", "std": "sd"})

mult = festive_multipliers(144).reset_index()
future = CAL[CAL["week_no"].between(145, 148)]
out = cold.merge(future, how="cross").merge(
    mult, on=["category", "festival_label"], how="left")
out["multiplier"] = out["multiplier"].fillna(1.0)
out["forecast_units"] = out["baseline_units"] * out["multiplier"]
price = WEEKLY.groupby("sku_id")["price_inr"].last()
out["price_inr"] = out["sku_id"].map(price)
out["value_inr"] = out["forecast_units"] * out["price_inr"]
out["n_weeks"] = out["n_weeks"].astype(int)
cols = ["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units",
        "multiplier", "forecast_units", "price_inr", "value_inr"]
out[cols].to_csv("outputs/forecast_cold_start.csv", index=False)

print("E3(b) results")
print(out[cols].round(2).to_string(index=False))
print(f"Cold-start total: {out['forecast_units'].sum():,.0f} units, "
      f"INR {out['value_inr'].sum():,.0f}")

# (c) reality check on Navratri weeks 143 and 144
navratri = mult[mult["festival_label"] == "Navratri"]
check = (WEEKLY[WEEKLY["week_no"].isin([143, 144])]
         .merge(cold[["sku_id", "category", "baseline_units"]], on="sku_id")
         .merge(navratri[["category", "multiplier"]], on="category"))
check["predicted"] = check["baseline_units"] * check["multiplier"]
check["ape"] = ape(check["weekly_units"], check["predicted"])
print("\nE3(c) results")
print(check[["sku_id", "week_no", "baseline_units", "multiplier",
             "predicted", "weekly_units", "ape"]]
      .round(2).to_string(index=False))
print(f"Mean APE: {check['ape'].mean():.1f}%")

# (d) baseline +/- 1.96 x SD / sqrt(n)
half = 1.96 * cold["sd"] / cold["n_weeks"] ** 0.5
cold = cold.assign(lower=cold["baseline_units"] - half,
                   upper=cold["baseline_units"] + half)
print("\nE3(d) results")
print(cold[["sku_id", "n_weeks", "baseline_units", "sd", "lower", "upper"]]
      .round(2).to_string(index=False))
