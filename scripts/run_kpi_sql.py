"""
Run KPI analysis: load cleaned data into SQLite, execute KPI queries, export to outputs/.
Produces: kpis.csv, revenue_by_region.csv, customer_segmentation.csv, monthly_growth.csv
"""
import os
import sqlite3
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)
DB_PATH = os.path.join(BASE_DIR, "data", "analytics.db")


def load_db(conn):
    for name in ["customers", "products", "transactions"]:
        path = os.path.join(CLEANED_DIR, f"{name}.csv")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Run data_preparation.py first: {path}")
        df = pd.read_csv(path)
        df.to_sql(name, conn, if_exists="replace", index=False)


def run_query(conn, sql):
    return pd.read_sql_query(sql, conn)


def main():
    conn = sqlite3.connect(DB_PATH)
    load_db(conn)

    # Monthly growth -> monthly_growth.csv
    monthly_sql = """
    WITH monthly_revenue AS (
        SELECT strftime('%Y-%m', transaction_date) AS month, SUM(revenue) AS revenue
        FROM transactions GROUP BY strftime('%Y-%m', transaction_date)
    ),
    monthly_with_lag AS (
        SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS prev_revenue
        FROM monthly_revenue
    )
    SELECT month, revenue, prev_revenue,
           ROUND(100.0 * (revenue - prev_revenue) / NULLIF(prev_revenue, 0), 2) AS revenue_growth_pct
    FROM monthly_with_lag ORDER BY month
    """
    run_query(conn, monthly_sql).to_csv(
        os.path.join(OUTPUT_DIR, "monthly_growth.csv"), index=False
    )
    print("Wrote outputs/monthly_growth.csv")

    # Revenue by region -> revenue_by_region.csv
    region_sql = """
    SELECT c.region, SUM(t.revenue) AS total_revenue,
           COUNT(DISTINCT t.transaction_id) AS transaction_count,
           ROUND(100.0 * SUM(t.revenue) / (SELECT SUM(revenue) FROM transactions), 2) AS revenue_contribution_pct
    FROM transactions t
    JOIN customers c ON t.customer_id = c.customer_id
    GROUP BY c.region ORDER BY total_revenue DESC
    """
    run_query(conn, region_sql).to_csv(
        os.path.join(OUTPUT_DIR, "revenue_by_region.csv"), index=False
    )
    print("Wrote outputs/revenue_by_region.csv")

    # Customer segmentation -> customer_segmentation.csv
    seg_sql = """
    WITH customer_revenue AS (
        SELECT t.customer_id, c.region, c.segment, c.age_group, c.signup_date,
               SUM(t.revenue) AS total_revenue, COUNT(DISTINCT t.transaction_id) AS order_count
        FROM transactions t JOIN customers c ON t.customer_id = c.customer_id
        GROUP BY t.customer_id, c.region, c.segment, c.age_group, c.signup_date
    ),
    percentiles AS (
        SELECT *, NTILE(5) OVER (ORDER BY total_revenue DESC) AS revenue_quintile
        FROM customer_revenue
    )
    SELECT customer_id, region, segment, age_group, signup_date, total_revenue, order_count,
           CASE WHEN revenue_quintile = 1 THEN 'High Value'
                WHEN revenue_quintile IN (2,3) THEN 'Mid Value' ELSE 'Low Value' END AS value_segment
    FROM percentiles ORDER BY total_revenue DESC
    """
    run_query(conn, seg_sql).to_csv(
        os.path.join(OUTPUT_DIR, "customer_segmentation.csv"), index=False
    )
    print("Wrote outputs/customer_segmentation.csv")

    # KPIs single-row summary -> kpis.csv
    kpi_sql = """
    SELECT
        (SELECT SUM(revenue) FROM transactions) AS total_revenue,
        (SELECT SUM(profit) FROM transactions) AS gross_profit,
        ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct,
        (SELECT COUNT(DISTINCT customer_id) FROM transactions t
         WHERE t.transaction_date >= date((SELECT MAX(transaction_date) FROM transactions), '-90 days')) AS active_customers_90d,
        (SELECT COUNT(DISTINCT customer_id) FROM customers) AS total_customers,
        ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT transaction_id), 0), 2) AS aov,
        (SELECT ROUND(100.0 * SUM(CASE WHEN cnt >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2)
         FROM (SELECT customer_id, COUNT(*) AS cnt FROM transactions GROUP BY customer_id)) AS repeat_purchase_rate_pct
    FROM transactions
    """
    run_query(conn, kpi_sql).to_csv(os.path.join(OUTPUT_DIR, "kpis.csv"), index=False)
    print("Wrote outputs/kpis.csv")

    # Revenue by category (for dashboard Page 4)
    cat_sql = """
    SELECT p.category, SUM(t.revenue) AS total_revenue,
           ROUND(100.0 * SUM(t.revenue) / (SELECT SUM(revenue) FROM transactions), 2) AS revenue_contribution_pct
    FROM transactions t JOIN products p ON t.product_id = p.product_id
    GROUP BY p.category ORDER BY total_revenue DESC
    """
    run_query(conn, cat_sql).to_csv(
        os.path.join(OUTPUT_DIR, "revenue_by_category.csv"), index=False
    )
    print("Wrote outputs/revenue_by_category.csv")

    # Low-margin products (for dashboard Page 4)
    low_margin_sql = """
    WITH product_margin AS (
        SELECT p.product_id, p.category, SUM(t.revenue) AS revenue, SUM(t.profit) AS profit,
               ROUND(100.0 * SUM(t.profit) / NULLIF(SUM(t.revenue), 0), 2) AS margin_pct
        FROM transactions t JOIN products p ON t.product_id = p.product_id
        GROUP BY p.product_id, p.category
    )
    SELECT * FROM product_margin WHERE margin_pct < 20 ORDER BY margin_pct ASC
    """
    run_query(conn, low_margin_sql).to_csv(
        os.path.join(OUTPUT_DIR, "low_margin_products.csv"), index=False
    )
    print("Wrote outputs/low_margin_products.csv")

    conn.close()
    print("KPI export done.")


if __name__ == "__main__":
    main()
