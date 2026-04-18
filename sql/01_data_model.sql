
 DATA MODEL: Joins all four tables into unified base view


WITH base_data AS (
    SELECT
        s.product_id,
        s.product_name,
        s.category,
        s.date,
        s.sales_price,
        s.units_sold,
        d.discount_pct,
        d.discount_reason,
        i.cost_price,
        i.base_price,
        i.stock_units,
        i.days_of_supply,
        c.competitor_price,
        c.competitor_name
    FROM sales s
    JOIN discounts d          ON s.product_id = d.product_id AND s.date = d.date
    JOIN inventory i          ON s.product_id = i.product_id
    LEFT JOIN competitor_prices c ON s.product_id = c.product_id
)
SELECT * FROM base_data;