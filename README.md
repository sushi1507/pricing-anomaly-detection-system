# Pricing Anomaly Detection System

**Rule-based pricing anomaly detection using SQL and Python — flags margin leakage, price gaps, and threshold deviations across SKUs.**


## Problem

Revenue leakage due to inconsistent pricing decisions — products being discounted beyond acceptable thresholds, priced above competitors without justification, or leaving money on the table when competitor prices are higher.

## Solution

A rule-based anomaly detection system that integrates four data sources (sales, discounts, inventory, competitor prices) into a unified SQL data model, computes core pricing KPIs, and flags anomalies automatically using threshold deviation bands.


## Features

- Unified SQL data model joining 4 tables (sales, discounts, inventory, competitor prices)
- KPI computation: Margin%, Discount%, Margin Leakage, Price Gap, Uplift Opportunity
- Threshold-based classification: **Overpriced Risk / Competitive / Upside Opportunity** (bands: +15% / -8%)
- Rolling average trend analysis with price spike detection
- Alert-style leakage tiers: CRITICAL / HIGH / MEDIUM / LOW
- Automated weekly pipeline output

## Fraud Analytics Connection

> At its core, this system identifies what doesn't look normal in pricing data — the same methodology used in financial fraud detection. Define normal behavior → detect deviation → classify severity → recommend action. The SQL window functions and threshold logic here mirror exactly how transaction anomaly detection systems work in banking.


## Tech Stack

SQL · Python (Pandas) · Power BI · Excel

## Run It

```bash
pip install pandas
python analysis.py
```

## Folder Structure
pricing-anomaly-detection-system/
├── data/               ← sales, discounts, inventory, competitor prices
├── sql/                ← 4 SQL files (data model → KPIs → anomaly detection → trends)
├── analysis.py         ← Python pipeline
├── README.md
└── requirements.txt


---

*Author: Anoushka Rathore | [LinkedIn](https://linkedin.com/in/anoushka-rathore-452b22259) | [Blog](https://whereshadowsrest.wordpress.com)*