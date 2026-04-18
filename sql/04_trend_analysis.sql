
TREND ANALYSIS: Rolling averages + week-over-week change
 Detects price drift and discount escalation over time


-- Rolling 3-week average price per product
SELECT
    product_id,
    date,
    sales_price,
    ROUND(
        AVG(sales_price) OVER (
            PARTITION BY product_id
            ORDER BY date
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    )                                       AS rolling_3w_avg_price,

    -- Deviation from rolling average
    ROUND(
        sales_price - AVG(sales_price) OVER (
            PARTITION BY product_id
            ORDER BY date
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2
    )                                       AS deviation_from_rolling_avg,

    -- Flag if current price deviates more than 10% from rolling avg
    CASE
        WHEN ABS(sales_price - AVG(sales_price) OVER (
            PARTITION BY product_id
            ORDER BY date
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        )) / AVG(sales_price) OVER (
            PARTITION BY product_id
            ORDER BY date
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) > 0.10
        THEN 'PRICE SPIKE DETECTED'
        ELSE 'Stable'
    END                                     AS trend_alert

FROM sales
ORDER BY product_id, date;