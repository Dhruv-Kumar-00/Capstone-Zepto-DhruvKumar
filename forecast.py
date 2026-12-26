"""B1 and B2: forecast functions (R2, R4, R5) and the forecast from origin 144."""
import os
import pandas as pd

WEEKLY = pd.read_csv("data/weekly_demand.csv")
SKU = pd.read_csv("data/sku_master.csv")
CAL = pd.read_csv("data/calendar.csv")[
    ["week_no", "week_start", "festival_label"]].drop_duplicates()


def baseline(week):
    """R2: mean of non-festive weekly_units in weeks week-12 to week-1.
    Only SKUs with at least 4 such weeks are returned."""
    past = WEEKLY[WEEKLY["week_no"].between(week - 12, week - 1)
                  & (WEEKLY["is_festive_week"] == 0)]
    stats = past.groupby("sku_id")["weekly_units"].agg(["mean", "count"])
    return stats.loc[stats["count"] >= 4, "mean"].rename("baseline_units")


def festive_multipliers(origin):
    """R4: mean festive ratio per (category, festival_label),
    using only weeks up to the origin."""
    festive = WEEKLY[(WEEKLY["week_no"] <= origin)
                     & (WEEKLY["is_festive_week"] == 1)]
    parts = []
    for week, rows in festive.groupby("week_no"):
        ratio = rows["weekly_units"] / rows["sku_id"].map(baseline(week))  # R3
        parts.append(rows.assign(ratio=ratio))
    ratios = pd.concat(parts).dropna(subset=["ratio"])
    ratios = ratios.merge(SKU[["sku_id", "category"]], on="sku_id")
    return (ratios.groupby(["category", "festival_label"])["ratio"]
            .mean().rename("multiplier"))


def make_forecast(origin):
    """R5: forecast weeks origin+1 to origin+4 for qualifying SKUs."""
    history = WEEKLY[WEEKLY["week_no"] <= origin].sort_values("week_no")
    price = history.groupby("sku_id")["price_inr"].last()

    out = baseline(origin + 1).reset_index()
    out = out.merge(SKU[["sku_id", "category"]], on="sku_id")
    future = CAL[CAL["week_no"].between(origin + 1, origin + 4)]
    out = out.merge(future, how="cross")
    out = out.merge(festive_multipliers(origin).reset_index(),
                    on=["category", "festival_label"], how="left")
    # No festival means 1.
    # Assumption: a festival with no past data also gets 1.
    out["multiplier"] = out["multiplier"].fillna(1.0)
    out["forecast_units"] = out["baseline_units"] * out["multiplier"]
    out["price_inr"] = out["sku_id"].map(price)
    out["value_inr"] = out["forecast_units"] * out["price_inr"]

    columns = ["sku_id", "week_no", "week_start", "festival_label",
               "baseline_units", "multiplier", "forecast_units",
               "price_inr", "value_inr"]
    return out[columns].sort_values(["sku_id", "week_no"]).reset_index(drop=True)


if __name__ == "__main__":
    result = make_forecast(144)

    print("B1 results")
    print("Rows:", len(result), "| SKUs:", result["sku_id"].nunique())
    print(result.head(8).to_string(index=False))

    os.makedirs("outputs", exist_ok=True)
    result.to_csv("outputs/forecast_next4w.csv", index=False)

    totals = (result.groupby(["week_no", "week_start"])
              [["forecast_units", "value_inr"]].sum().reset_index())
    print("\nB2 results")
    print("Cluster totals per forecast week (units and INR)")
    print(totals.to_string(index=False, float_format="{:,.0f}".format))

    cold = SKU[~SKU["sku_id"].isin(result["sku_id"])]
    print("\nCold-start SKUs left out:")
    print(cold[["sku_id", "sku_name", "category", "launch_date"]]
          .to_string(index=False))
