"""
Pricing Anomaly Detection System
Author: Anoushka Rathore | github.com/sushi1507
"""

import pandas as pd

# Load data
sales       = pd.read_csv("data/sales.csv")
discounts   = pd.read_csv("data/discounts.csv")
inventory   = pd.read_csv("data/inventory.csv")
competitor  = pd.read_csv("data/competitor_prices.csv")

# Merge all tables
df = (sales
      .merge(discounts,  on=["product_id", "date"])
      .merge(inventory,  on="product_id")
      .merge(competitor, on="product_id"))

# Compute KPIs
df["margin_pct"]      = ((df["sales_price"] - df["cost_price"]) / df["sales_price"] * 100).round(2)
df["margin_leakage"]  = (df["units_sold"] * (df["base_price"] - df["sales_price"])).round(2)
df["price_gap"]       = (df["sales_price"] - df["competitor_price"]).round(2)
df["price_gap_pct"]   = ((df["price_gap"] / df["competitor_price"]) * 100).round(2)
df["uplift"]          = (df["units_sold"] * (df["competitor_price"] - df["sales_price"])).round(2)

# Classify price position
def classify(pct):
    if pct > 15:   return "Overpriced Risk"
    elif pct < -8: return "Upside Opportunity"
    else:          return "Competitive"

df["price_classification"] = df["price_gap_pct"].apply(classify)

# Leakage alert
def leakage_tier(val):
    if val > 5000:  return "CRITICAL"
    elif val > 2000: return "HIGH"
    elif val > 500:  return "MEDIUM"
    else:            return "LOW"

df["leakage_tier"] = df["margin_leakage"].apply(leakage_tier)

# Summary
print("=" * 55)
print("  PRICING ANOMALY DETECTION — SUMMARY REPORT")
print("=" * 55)
print(f"\nSKUs analyzed: {df['product_id'].nunique()}")
print(f"Total margin leakage: ₹{df['margin_leakage'].sum():,.0f}")
print(f"Avg margin %: {df['margin_pct'].mean():.1f}%")
print(f"\nPrice Classifications:")
print(df["price_classification"].value_counts().to_string())
print(f"\nLeakage Tiers:")
print(df["leakage_tier"].value_counts().to_string())

print("\n--- FULL REPORT ---")
cols = ["product_id","product_name","category","margin_pct",
        "price_gap_pct","price_classification","leakage_tier","margin_leakage"]
print(df[cols].to_string(index=False))

df.to_csv("pricing_analysis_output.csv", index=False)
print("\n✓ Saved to pricing_analysis_output.csv")