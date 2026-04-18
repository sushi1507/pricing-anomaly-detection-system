
 KPI CALCULATION: Margin%, Discount%, Margin Leakage,
                Price Gap, Uplift Opportunity

WITH base_data AS (
    SELECT
        s.product_id,
        s.product_name,
        s.category,
        s.sales_price,
        s.units_sold,
        d.discount_pct,
        i.cost_price,
        i.base_price,
        c.competitor_price
    FROM sales s
    JOIN discounts d          ON s.product_id = d.product_id AND s.date = d.date
    JOIN inventory i          ON s.product_id = i.product_id
    LEFT JOIN competitor_prices c ON s.product_id = c.product_id
),
kpi_table AS (
    SELECT
        product_id,
        product_name,
        category,
        ROUND(AVG(sales_price), 2)                                      AS avg_selling_price,
        ROUND(AVG(discount_pct), 2)                                     AS avg_discount_pct,
        cost_price,
        base_price,
        competitor_price,
        SUM(units_sold)                                                 AS total_units,

        -- KPI 1: Margin %
        ROUND(
            (AVG(sales_price) - cost_price) / AVG(sales_price) * 100, 2
        )                                                               AS margin_pct,

        -- KPI 2: Margin Leakage (money lost to discounts)
        ROUND(
            SUM(units_sold) * (base_price - cost_price)
            - SUM(units_sold) * (AVG(sales_price) - cost_price), 2
        )                                                               AS margin_leakage,

        -- KPI 3: Price Gap vs Competitor
        ROUND(AVG(sales_price) - competitor_price, 2)                  AS price_gap,

        -- KPI 4: Uplift Opportunity
        ROUND(SUM(units_sold) * (competitor_price - AVG(sales_price)), 2)
                                                                        AS uplift_opportunity
    FROM base_data
    GROUP BY product_id, product_name, category, cost_price, base_price, competitor_price
)
SELECT * FROM kpi_table
ORDER BY margin_leakage DESC;