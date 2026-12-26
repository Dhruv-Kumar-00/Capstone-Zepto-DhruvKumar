"""C1 and C2: backtest at origins 94, 113, 134 and accuracy tables."""
import os
import pandas as pd
from forecast import make_forecast, WEEKLY, SKU


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


parts = []
for origin in [94, 113, 134]:
    result = make_forecast(origin)
    result.insert(0, "origin", origin)
    parts.append(result)
bt = pd.concat(parts, ignore_index=True)

# attach what actually sold
bt = bt.merge(WEEKLY[["sku_id", "week_no", "weekly_units"]],
              on=["sku_id", "week_no"], how="left")

bt["no_uplift_units"] = bt["baseline_units"]
bt["ape"] = ape(bt["weekly_units"], bt["forecast_units"])
bt["ape_no_uplift"] = ape(bt["weekly_units"], bt["no_uplift_units"])

os.makedirs("outputs", exist_ok=True)
bt.to_csv("outputs/backtest.csv", index=False)

print("C1 results")
print("Rows:", len(bt))
print(bt.groupby("origin").size().to_string())
print("Missing actuals:", bt["weekly_units"].isna().sum())

# C2: MAPE is the mean of ape
bt = bt.merge(SKU[["sku_id", "category"]], on="sku_id")
bt["week_type"] = bt["festival_label"].notna().map(
    {True: "Festive", False: "Non-festive"})
cols = ["ape", "ape_no_uplift"]
names = {"ape": "model_mape", "ape_no_uplift": "no_uplift_mape"}

print("\nC2 results (MAPE in percent)")
print("\nOverall")
print(bt[cols].mean().rename(names).round(1).to_string())

for group in ["week_type", "category"]:
    table = bt.groupby(group)[cols].mean().rename(columns=names).round(1)
    table["rows"] = bt.groupby(group).size()
    print("\nBy", group)
    print(table.to_string())




# C3: accuracy band
e = (bt["weekly_units"] - bt["forecast_units"]) / bt["forecast_units"]
mu, s = e.mean(), e.std()  # sample standard deviation
low, high = 1 + mu - 1.96 * s, 1 + mu + 1.96 * s

within_1s = e.between(mu - s, mu + s).mean() * 100
within_2s = e.between(mu - 2 * s, mu + 2 * s).mean() * 100
in_band = bt["weekly_units"].between(bt["forecast_units"] * low,
                                     bt["forecast_units"] * high).mean() * 100

nxt = pd.read_csv("outputs/forecast_next4w.csv")
nxt["lower_units"] = nxt["forecast_units"] * low
nxt["upper_units"] = nxt["forecast_units"] * high
nxt.to_csv("outputs/forecast_next4w.csv", index=False)

# check: cutting off all later data must not change any forecast
import forecast
full = forecast.WEEKLY
for origin in [94, 113, 134]:
    before = make_forecast(origin)
    forecast.WEEKLY = full[full["week_no"] <= origin]
    pd.testing.assert_frame_equal(before, make_forecast(origin))
    forecast.WEEKLY = full

print("\nC3 results")
print(f"mu = {mu:.4f}, s = {s:.4f}")
print(f"Band: forecast x {low:.4f} to forecast x {high:.4f}")
print(f"Within 1 s: {within_1s:.1f}% (empirical rule 68%)")
print(f"Within 2 s: {within_2s:.1f}% (empirical rule 95%)")
print(f"Actuals inside band: {in_band:.1f}%")
print("No-future-data check passed for origins 94, 113, 134")
