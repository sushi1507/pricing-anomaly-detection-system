
 ANOMALY DETECTION: Flags pricing anomalies using
- threshold deviation bands (+/- 8-15%)
-Classifications: Overpriced Risk / Competitive / Upside Opportunity


WITH base_data AS (
    SELECT
        s.product_id, s.product_name, s.category,
        s.sales_price, s.units_sold, d.discount_pct,
        i.cost_price, i.base_price, c.competitor_price
    FROM sales s
    JOIN discounts d ON s.product_id = d.product_id AND s.date = d.date
    JOIN inventory i ON s.product_id = i.product_id
    LEFT JOIN competitor_prices c ON s.product_id = c.product_id
),
kpi_table AS (
    SELECT
        product_id, product_name, category,
        ROUND(AVG(sales_price), 2)           AS avg_selling_price,
        ROUND(AVG(discount_pct), 2)          AS avg_discount_pct,
        cost_price, base_price, competitor_price,
        SUM(units_sold)                      AS total_units,
        ROUND((AVG(sales_price) - cost_price) / AVG(sales_price) * 100, 2) AS margin_pct,
        ROUND(
            SUM(units_sold) * (base_price - cost_price)
            - SUM(units_sold) * (AVG(sales_price) - cost_price), 2
        )                                    AS margin_leakage,
        ROUND(AVG(sales_price) - competitor_price, 2) AS price_gap,
        ROUND(
            (AVG(sales_price) - competitor_price) / competitor_price * 100, 2
        )                                    AS price_gap_pct
    FROM base_data
    GROUP BY product_id, product_name, category, cost_price, base_price, competitor_price
)
SELECT
    product_id,
    product_name,
    category,
    avg_selling_price,
    competitor_price,
    price_gap,
    price_gap_pct,
    margin_pct,
    avg_discount_pct,
    margin_leakage,

    -- Price Classification (threshold bands: 8% lower, 15% upper)
    CASE
        WHEN price_gap_pct > 15  THEN 'Overpriced Risk'
        WHEN price_gap_pct < -8  THEN 'Upside Opportunity'
        ELSE 'Competitive'
    END AS price_classification,

    -- Margin Leakage Alert
    CASE
        WHEN margin_leakage > 5000 THEN 'CRITICAL'
        WHEN margin_leakage > 2000 THEN 'HIGH'
        WHEN margin_leakage > 500  THEN 'MEDIUM'
        ELSE 'LOW'
    END AS leakage_tier,

    -- Discount Alert
    CASE
        WHEN avg_discount_pct > 20 THEN 'HIGH DISCOUNT — Review policy'
        WHEN avg_discount_pct > 10 THEN 'MODERATE — Monitor'
        ELSE 'Normal'
    END AS discount_alert,

    -- Combined Action Flag
    CASE
        WHEN price_gap_pct > 15 AND margin_leakage > 2000
            THEN 'URGENT: Overpriced AND high leakage'
        WHEN price_gap_pct < -8 AND avg_discount_pct < 5
            THEN 'OPPORTUNITY: Can raise price profitably'
        WHEN avg_discount_pct > 15 AND margin_pct < 20
            THEN 'WARNING: High discount eroding margin'
        ELSE 'No immediate action'
    END AS recommended_action

FROM kpi_table
ORDER BY margin_leakage DESC;