-- =============================================================================
-- KPI Engineering - Core analytics for BI pipeline
-- Run via scripts/run_kpi_sql.py to export CSVs to outputs/
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1) Revenue KPIs
-- -----------------------------------------------------------------------------
-- Total Revenue, Monthly Revenue Growth %, Revenue by Region, Category, Channel

-- Monthly revenue with growth (for monthly_growth.csv)
WITH monthly_revenue AS (
    SELECT
        strftime('%Y-%m', t.transaction_date) AS month,
        SUM(t.revenue) AS revenue
    FROM transactions t
    GROUP BY strftime('%Y-%m', t.transaction_date)
),
monthly_with_lag AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (ORDER BY month) AS prev_revenue
    FROM monthly_revenue
)
SELECT
    month,
    revenue,
    prev_revenue,
    ROUND(100.0 * (revenue - prev_revenue) / NULLIF(prev_revenue, 0), 2) AS revenue_growth_pct
FROM monthly_with_lag
ORDER BY month;

-- Revenue by Region (for revenue_by_region.csv)
SELECT
    c.region,
    SUM(t.revenue) AS total_revenue,
    COUNT(DISTINCT t.transaction_id) AS transaction_count,
    ROUND(100.0 * SUM(t.revenue) / (SELECT SUM(revenue) FROM transactions), 2) AS revenue_contribution_pct
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
GROUP BY c.region
ORDER BY total_revenue DESC;

-- Revenue by Category
SELECT
    p.category,
    SUM(t.revenue) AS total_revenue,
    ROUND(100.0 * SUM(t.revenue) / (SELECT SUM(revenue) FROM transactions), 2) AS revenue_contribution_pct
FROM transactions t
JOIN products p ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;

-- Revenue by Channel
SELECT
    channel,
    SUM(revenue) AS total_revenue,
    ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM transactions), 2) AS revenue_contribution_pct
FROM transactions
GROUP BY channel
ORDER BY total_revenue DESC;

-- -----------------------------------------------------------------------------
-- 2) Profit KPIs
-- -----------------------------------------------------------------------------
-- Gross Profit, Profit Margin %, Profit by Region, Low-margin products

-- Summary profit KPIs (for kpis.csv rollup - single row)
SELECT
    SUM(revenue) AS total_revenue,
    SUM(profit) AS gross_profit,
    ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct
FROM transactions;

-- Profit by Region
SELECT
    c.region,
    SUM(t.profit) AS total_profit,
    SUM(t.revenue) AS total_revenue,
    ROUND(100.0 * SUM(t.profit) / NULLIF(SUM(t.revenue), 0), 2) AS profit_margin_pct
FROM transactions t
JOIN customers c ON t.customer_id = c.customer_id
GROUP BY c.region
ORDER BY total_profit DESC;

-- Low-margin products (margin below 20%)
WITH product_margin AS (
    SELECT
        p.product_id,
        p.category,
        SUM(t.revenue) AS revenue,
        SUM(t.profit) AS profit,
        ROUND(100.0 * SUM(t.profit) / NULLIF(SUM(t.revenue), 0), 2) AS margin_pct
    FROM transactions t
    JOIN products p ON t.product_id = p.product_id
    GROUP BY p.product_id, p.category
)
SELECT * FROM product_margin
WHERE margin_pct < 20
ORDER BY margin_pct ASC;

-- -----------------------------------------------------------------------------
-- 3) Customer KPIs
-- -----------------------------------------------------------------------------
-- Total Customers, Active (last 90 days), Revenue per Customer, Repeat Rate, CLV

-- Active customers (last 90 days from max date)
WITH max_dt AS (
    SELECT MAX(transaction_date) AS md FROM transactions
),
active_customers AS (
    SELECT COUNT(DISTINCT t.customer_id) AS active_count
    FROM transactions t, max_dt
    WHERE t.transaction_date >= date(max_dt.md, '-90 days')
)
SELECT active_count FROM active_customers;

-- Revenue per customer & repeat purchase rate (for kpis / customer_segmentation)
WITH customer_stats AS (
    SELECT
        t.customer_id,
        SUM(t.revenue) AS total_revenue,
        COUNT(DISTINCT t.transaction_id) AS order_count
    FROM transactions t
    GROUP BY t.customer_id
),
totals AS (
    SELECT
        COUNT(*) AS total_customers,
        SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
        SUM(total_revenue) AS total_revenue
    FROM customer_stats
)
SELECT
    total_customers,
    repeat_customers,
    ROUND(100.0 * repeat_customers / NULLIF(total_customers, 0), 2) AS repeat_purchase_rate_pct,
    ROUND(total_revenue / NULLIF(total_customers, 0), 2) AS revenue_per_customer
FROM totals;

-- Customer segmentation by value (High / Mid / Low) for customer_segmentation.csv
WITH customer_revenue AS (
    SELECT
        t.customer_id,
        c.region,
        c.segment,
        c.age_group,
        c.signup_date,
        SUM(t.revenue) AS total_revenue,
        COUNT(DISTINCT t.transaction_id) AS order_count
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    GROUP BY t.customer_id, c.region, c.segment, c.age_group, c.signup_date
),
percentiles AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY total_revenue DESC) AS revenue_quintile
    FROM customer_revenue
)
SELECT
    customer_id,
    region,
    segment,
    age_group,
    signup_date,
    total_revenue,
    order_count,
    CASE
        WHEN revenue_quintile = 1 THEN 'High Value'
        WHEN revenue_quintile IN (2, 3) THEN 'Mid Value'
        ELSE 'Low Value'
    END AS value_segment
FROM percentiles
ORDER BY total_revenue DESC;

-- -----------------------------------------------------------------------------
-- 4) Operational KPIs
-- -----------------------------------------------------------------------------
-- AOV, Sales per Region, Contribution %

-- Average Order Value (AOV)
SELECT
    ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT transaction_id), 0), 2) AS aov
FROM transactions;

-- Sales per region (transaction count + revenue contribution) - already in revenue_by_region
-- Inventory turnover proxy: orders per product (simplified)
SELECT
    p.product_id,
    p.category,
    SUM(t.quantity) AS total_quantity_sold,
    COUNT(DISTINCT t.transaction_id) AS order_count
FROM transactions t
JOIN products p ON t.product_id = p.product_id
GROUP BY p.product_id, p.category
ORDER BY total_quantity_sold DESC;
