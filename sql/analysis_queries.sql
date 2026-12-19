-- ============================================================================
-- SALES ANALYTICS - SQL ANALYSIS QUERIES
-- Dialect : SQLite (tested against data/processed/sales_data.db, table `sales`)
--           To build the database from the cleaned CSV, run:
--               python scripts/run_sql.py
-- Notes   : For MySQL  use DATE_FORMAT(order_date, '%Y-%m') instead of
--           strftime('%Y-%m', order_date).
--           For SQL Server use FORMAT(order_date, 'yyyy-MM') or
--           CONVERT(varchar(7), order_date, 120), and TOP 10 instead of LIMIT.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- Query 1: Executive summary - headline KPIs
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*)                                        AS total_orders,
    ROUND(SUM(sales), 2)                            AS total_revenue,
    ROUND(SUM(profit), 2)                           AS total_profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2)      AS profit_margin_pct,
    ROUND(AVG(sales), 2)                            AS avg_order_value,
    SUM(quantity)                                   AS total_units,
    COUNT(DISTINCT customer_id)                     AS unique_customers
FROM sales;


-- ----------------------------------------------------------------------------
-- Query 2: Monthly revenue and profit trend
-- ----------------------------------------------------------------------------
SELECT
    strftime('%Y-%m', order_date)   AS month,
    COUNT(*)                        AS orders,
    ROUND(SUM(sales), 2)            AS revenue,
    ROUND(SUM(profit), 2)           AS profit
FROM sales
GROUP BY month
ORDER BY month;


-- ----------------------------------------------------------------------------
-- Query 3: Performance by product category
-- ----------------------------------------------------------------------------
SELECT
    category,
    COUNT(*)                          AS orders,
    ROUND(SUM(sales), 2)              AS revenue,
    ROUND(SUM(profit), 2)             AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
FROM sales
GROUP BY category
ORDER BY revenue DESC;


-- ----------------------------------------------------------------------------
-- Query 4: Region x Category revenue matrix (pivot style)
-- ----------------------------------------------------------------------------
SELECT
    region,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(CASE WHEN category = 'Electronics'     THEN sales ELSE 0 END), 2) AS electronics,
    ROUND(SUM(CASE WHEN category = 'Furniture'       THEN sales ELSE 0 END), 2) AS furniture,
    ROUND(SUM(CASE WHEN category = 'Office Supplies' THEN sales ELSE 0 END), 2) AS office_supplies,
    ROUND(SUM(CASE WHEN category = 'Apparel'         THEN sales ELSE 0 END), 2) AS apparel,
    ROUND(SUM(CASE WHEN category = 'Groceries'       THEN sales ELSE 0 END), 2) AS groceries
FROM sales
GROUP BY region
ORDER BY total_revenue DESC;


-- ----------------------------------------------------------------------------
-- Query 5: Top 10 products by revenue
-- ----------------------------------------------------------------------------
SELECT
    product_name,
    category,
    SUM(quantity)         AS units_sold,
    ROUND(SUM(sales), 2)  AS revenue,
    ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY product_name, category
ORDER BY revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 6: Top 10 customers by lifetime revenue
-- ----------------------------------------------------------------------------
SELECT
    customer_id,
    customer_name,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS lifetime_revenue
FROM sales
GROUP BY customer_id, customer_name
ORDER BY lifetime_revenue DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 7: Profit margin by sub-category (find low-margin lines)
-- ----------------------------------------------------------------------------
SELECT
    sub_category,
    COUNT(*)                          AS orders,
    ROUND(SUM(sales), 2)              AS revenue,
    ROUND(SUM(profit), 2)             AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
FROM sales
GROUP BY sub_category
ORDER BY profit_margin_pct ASC;


-- ----------------------------------------------------------------------------
-- Query 8: Customer segment analysis
-- ----------------------------------------------------------------------------
SELECT
    segment,
    COUNT(*)                                  AS orders,
    ROUND(SUM(sales), 2)                      AS revenue,
    ROUND(SUM(profit), 2)                     AS profit,
    ROUND(AVG(sales), 2)                      AS avg_order_value
FROM sales
GROUP BY segment
ORDER BY revenue DESC;


-- ----------------------------------------------------------------------------
-- Query 9: Year-over-year revenue growth (window function)
-- ----------------------------------------------------------------------------
WITH yearly AS (
    SELECT
        order_year            AS year,
        ROUND(SUM(sales), 2)  AS revenue
    FROM sales
    GROUP BY order_year
)
SELECT
    year,
    revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year))
          / LAG(revenue) OVER (ORDER BY year), 2) AS yoy_growth_pct
FROM yearly
ORDER BY year;


-- ----------------------------------------------------------------------------
-- Query 10: Discount bands vs profitability (do discounts destroy margin?)
-- ----------------------------------------------------------------------------
SELECT
    CASE
        WHEN discount = 0    THEN '0%'
        WHEN discount <= 0.1 THEN '1-10%'
        WHEN discount <= 0.2 THEN '11-20%'
        WHEN discount <= 0.3 THEN '21-30%'
        ELSE 'Over 30%'
    END                                   AS discount_band,
    COUNT(*)                              AS orders,
    ROUND(SUM(sales), 2)                  AS revenue,
    ROUND(SUM(profit), 2)                 AS profit,
    ROUND(100.0 * SUM(profit) / SUM(sales), 2) AS profit_margin_pct
FROM sales
GROUP BY discount_band
ORDER BY MIN(discount);


-- ----------------------------------------------------------------------------
-- Query 11: Running cumulative revenue by month (window function)
-- ----------------------------------------------------------------------------
WITH monthly AS (
    SELECT
        strftime('%Y-%m', order_date) AS month,
        ROUND(SUM(sales), 2)          AS revenue
    FROM sales
    GROUP BY month
)
SELECT
    month,
    revenue,
    ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS cumulative_revenue
FROM monthly
ORDER BY month;


-- ----------------------------------------------------------------------------
-- Query 12: Repeat customers (more than one order)
-- ----------------------------------------------------------------------------
SELECT
    customer_id,
    customer_name,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS lifetime_revenue
FROM sales
GROUP BY customer_id, customer_name
HAVING COUNT(*) > 1
ORDER BY lifetime_revenue DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- Query 13: Monthly profit by category (source table for Power BI matrix)
-- ----------------------------------------------------------------------------
SELECT
    strftime('%Y-%m', order_date) AS month,
    category,
    ROUND(SUM(sales), 2)          AS revenue,
    ROUND(SUM(profit), 2)         AS profit
FROM sales
GROUP BY month, category
ORDER BY month, category;


-- ----------------------------------------------------------------------------
-- Query 14: Best-selling product in each region (ROW_NUMBER window)
-- ----------------------------------------------------------------------------
WITH ranked AS (
    SELECT
        region,
        product_name,
        ROUND(SUM(sales), 2) AS revenue,
        ROW_NUMBER() OVER (
            PARTITION BY region
            ORDER BY SUM(sales) DESC
        ) AS rnk
    FROM sales
    GROUP BY region, product_name
)
SELECT
    region,
    product_name AS top_product,
    revenue
FROM ranked
WHERE rnk = 1
ORDER BY revenue DESC;


-- ----------------------------------------------------------------------------
-- Query 15: Average shipping time (days) by ship mode
-- ----------------------------------------------------------------------------
SELECT
    ship_mode,
    COUNT(*)                                  AS orders,
    ROUND(AVG(julianday(ship_date) - julianday(order_date)), 2) AS avg_ship_days
FROM sales
GROUP BY ship_mode
ORDER BY avg_ship_days DESC;
