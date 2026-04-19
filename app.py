"""
Pricing Anomaly Detection Dashboard
=====================================
Author: Anoushka Rathore | github.com/sushi1507
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Pricing Anomaly Detection",
    page_icon="📊",
    layout="wide"
)

# ─────────────────────────────────────────────
# LOAD + MERGE DATA
# ─────────────────────────────────────────────

@st.cache_data
def load_data():
    sales      = pd.read_csv("data/sales.csv")
    discounts  = pd.read_csv("data/discounts.csv")
    inventory  = pd.read_csv("data/inventory.csv")
    competitor = pd.read_csv("data/competitor_prices.csv")

    df = (sales
          .merge(discounts,  on=["product_id", "date"])
          .merge(inventory,  on="product_id")
          .merge(competitor, on="product_id"))

    # KPIs
    df["margin_pct"]     = ((df["sales_price"] - df["cost_price"]) / df["sales_price"] * 100).round(2)
    df["margin_leakage"] = (df["units_sold"] * (df["base_price"] - df["sales_price"])).round(2)
    df["price_gap"]      = (df["sales_price"] - df["competitor_price"]).round(2)
    df["price_gap_pct"]  = ((df["price_gap"] / df["competitor_price"]) * 100).round(2)
    df["uplift"]         = (df["units_sold"] * (df["competitor_price"] - df["sales_price"])).round(2)

    # Classifications
    def classify_price(pct):
        if pct > 15:    return "Overpriced Risk"
        elif pct < -8:  return "Upside Opportunity"
        else:           return "Competitive"

    def leakage_tier(val):
        if val > 5000:   return "CRITICAL"
        elif val > 2000: return "HIGH"
        elif val > 500:  return "MEDIUM"
        else:            return "LOW"

    def discount_alert(pct):
        if pct > 20:   return "HIGH DISCOUNT"
        elif pct > 10: return "MODERATE"
        else:          return "NORMAL"

    df["price_classification"] = df["price_gap_pct"].apply(classify_price)
    df["leakage_tier"]         = df["margin_leakage"].apply(leakage_tier)
    df["discount_alert"]       = df["discount_pct"].apply(discount_alert)

    return df

df = load_data()

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────

st.title("📊 Pricing Anomaly Detection System")
st.caption("Rule-based anomaly detection for SKU pricing | Anoushka Rathore | github.com/sushi1507")
st.divider()

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────

st.sidebar.header("🔧 Filters")
st.sidebar.markdown("Adjust thresholds to recalibrate anomaly detection.")

upper_band = st.sidebar.slider("Overpriced threshold (%)", 5, 30, 15)
lower_band = st.sidebar.slider("Upside threshold (%)", -20, -2, -8)
discount_thresh = st.sidebar.slider("High discount threshold (%)", 5, 35, 20)

selected_category = st.sidebar.multiselect(
    "Filter by Category",
    options=df["category"].unique(),
    default=list(df["category"].unique())
)

# Apply filters
df_filtered = df[df["category"].isin(selected_category)].copy()
df_filtered["price_classification"] = df_filtered["price_gap_pct"].apply(
    lambda pct: "Overpriced Risk" if pct > upper_band
    else ("Upside Opportunity" if pct < lower_band else "Competitive")
)
df_filtered["discount_alert"] = df_filtered["discount_pct"].apply(
    lambda x: "HIGH DISCOUNT" if x > discount_thresh
    else ("MODERATE" if x > discount_thresh / 2 else "NORMAL")
)

# ─────────────────────────────────────────────
# ROW 1: KPI METRICS
# ─────────────────────────────────────────────

st.subheader("📈 Key Performance Indicators")
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("SKUs Analyzed",       df_filtered["product_id"].nunique())
col2.metric("Avg Margin %",        f"{df_filtered['margin_pct'].mean():.1f}%")
col3.metric("Total Margin Leakage",f"₹{df_filtered['margin_leakage'].sum():,.0f}")
col4.metric("Overpriced SKUs",     (df_filtered['price_classification'] == 'Overpriced Risk').sum())
col5.metric("Upside Opportunities",(df_filtered['price_classification'] == 'Upside Opportunity').sum())

st.divider()

# ─────────────────────────────────────────────
# ROW 2: CHARTS
# ─────────────────────────────────────────────

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown("#### Price Classification")
    pc = df_filtered["price_classification"].value_counts().reset_index()
    pc.columns = ["Classification", "Count"]
    st.bar_chart(pc.set_index("Classification"))

with col_b:
    st.markdown("#### Margin Leakage Tier")
    lt = df_filtered["leakage_tier"].value_counts().reset_index()
    lt.columns = ["Leakage Tier", "Count"]
    st.bar_chart(lt.set_index("Leakage Tier"))

with col_c:
    st.markdown("#### Discount Alert Distribution")
    da = df_filtered["discount_alert"].value_counts().reset_index()
    da.columns = ["Discount Alert", "Count"]
    st.bar_chart(da.set_index("Discount Alert"))

st.divider()

# ─────────────────────────────────────────────
# ROW 3: ANOMALY TABLE
# ─────────────────────────────────────────────

st.subheader("🚨 Anomaly Detection — Full SKU Report")

# Colour coding
def color_classification(val):
    if val == "Overpriced Risk":      return "background-color: #ff4b4b; color: white"
    elif val == "Upside Opportunity": return "background-color: #ffa500; color: white"
    else:                             return "background-color: #21c354; color: white"

def color_leakage(val):
    if val == "CRITICAL": return "background-color: #ff4b4b; color: white"
    elif val == "HIGH":   return "background-color: #ff8c00; color: white"
    elif val == "MEDIUM": return "background-color: #ffd700; color: black"
    else:                 return ""

display_cols = [
    "product_id", "product_name", "category",
    "sales_price", "competitor_price",
    "price_gap_pct", "price_classification",
    "margin_pct", "discount_pct",
    "margin_leakage", "leakage_tier"
]

display_df = df_filtered[display_cols].drop_duplicates("product_id").sort_values(
    "margin_leakage", ascending=False
)

styled = (display_df.style
    .map(color_classification, subset=["price_classification"])
    .map(color_leakage,        subset=["leakage_tier"])
    .format({
        "sales_price":      "₹{:.2f}",
        "competitor_price": "₹{:.2f}",
        "price_gap_pct":    "{:.1f}%",
        "margin_pct":       "{:.1f}%",
        "discount_pct":     "{:.1f}%",
        "margin_leakage":   "₹{:.0f}",
    })
)

st.dataframe(styled, use_container_width=True, hide_index=True)

st.divider()

# ─────────────────────────────────────────────
# ROW 4: CRITICAL ALERTS
# ─────────────────────────────────────────────

st.subheader("⚠️ Critical Action Queue")

critical = df_filtered[
    (df_filtered["leakage_tier"].isin(["CRITICAL", "HIGH"])) |
    (df_filtered["price_classification"] == "Overpriced Risk")
][["product_id", "product_name", "category",
   "price_classification", "leakage_tier",
   "margin_leakage", "price_gap_pct"]].drop_duplicates("product_id")

if len(critical) > 0:
    st.error(f"🚨 {len(critical)} SKUs require immediate pricing review")
    st.dataframe(critical.sort_values("margin_leakage", ascending=False),
                 use_container_width=True, hide_index=True)
else:
    st.success("✅ No critical pricing anomalies detected with current thresholds")

st.divider()

# ─────────────────────────────────────────────
# ROW 5: MARGIN TREND
# ─────────────────────────────────────────────

st.subheader("📉 Margin % by Product — Trend View")
margin_by_product = df_filtered.groupby(["product_id", "date"])["margin_pct"].mean().reset_index()
margin_pivot = margin_by_product.pivot(index="date", columns="product_id", values="margin_pct")
st.line_chart(margin_pivot)

st.caption("Anoushka Rathore | github.com/sushi1507 | linkedin.com/in/anoushka-rathore-452b22259")