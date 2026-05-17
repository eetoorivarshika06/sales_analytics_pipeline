"""
Sales Analytics Pipeline — Step 3: Load to SQL (SQLite)
========================================================
Creates a local SQLite database from the cleaned CSV and
runs all 5 analysis queries, printing results to console.

For PostgreSQL: uncomment the psycopg2 section and update
the connection string with your credentials.
"""

import pandas as pd
import sqlite3
import json
import os

CLEANED_PATH = "../data/clean_superstore.csv"
DB_PATH      = "../data/superstore.db"
SQL_PATH     = "../sql/analysis_queries.sql"

# ── Load cleaned data ──────────────────────────────────────
df = pd.read_csv(CLEANED_PATH, parse_dates=['Order Date', 'Ship Date'])
print(f"Loaded {len(df):,} rows")

# ── Create SQLite database ────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df.columns = [c.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'pct').replace('-', '_') for c in df.columns]
df.to_sql('superstore', conn, if_exists='replace', index=False)
print(f"✔  Written to SQLite: {DB_PATH}")

# ── Helper ────────────────────────────────────────────────
def run_query(label, sql):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print('='*60)
    result = pd.read_sql_query(sql, conn)
    print(result.to_string(index=False))
    return result

# ── Query 1: Revenue by region & category ─────────────────
run_query("Q1: Total Revenue by Region and Category", """
SELECT
    region,
    category,
    COUNT(DISTINCT order_id)           AS total_orders,
    SUM(quantity)                      AS units_sold,
    ROUND(SUM(sales), 2)               AS total_revenue,
    ROUND(SUM(profit), 2)              AS total_profit,
    ROUND(AVG(profit_margin_pct), 2)   AS avg_margin_pct
FROM superstore
GROUP BY region, category
ORDER BY total_revenue DESC
""")

# ── Query 2: Month-over-Month Growth (LAG equivalent) ─────
run_query("Q2: Month-over-Month Revenue Growth", """
WITH monthly AS (
    SELECT
        year, month, month_year,
        ROUND(SUM(sales), 2)  AS revenue,
        ROUND(SUM(profit), 2) AS profit
    FROM superstore
    GROUP BY year, month, month_year
),
with_prev AS (
    SELECT *,
        LAG(revenue) OVER (ORDER BY year, month) AS prev_rev
    FROM monthly
)
SELECT
    year, month_year,
    revenue,
    profit,
    ROUND(CASE WHEN prev_rev IS NULL OR prev_rev=0 THEN NULL
          ELSE (revenue - prev_rev) / prev_rev * 100 END, 2) AS mom_growth_pct
FROM with_prev
ORDER BY year, month
""")

# ── Query 3: Top 10 products by profit margin ─────────────
run_query("Q3: Top 10 Products by Profit Margin", """
SELECT
    product_name,
    category,
    sub_category,
    COUNT(*)                           AS order_count,
    ROUND(SUM(sales), 2)               AS total_sales,
    ROUND(SUM(profit), 2)              AS total_profit,
    ROUND(AVG(profit_margin_pct), 2)   AS avg_margin_pct
FROM superstore
GROUP BY product_name, category, sub_category
HAVING COUNT(*) >= 5
ORDER BY avg_margin_pct DESC
LIMIT 10
""")

# ── Query 4: Discount impact ──────────────────────────────
run_query("Q4: Discount Impact on Profit", """
SELECT
    CASE
        WHEN discount = 0     THEN '0%'
        WHEN discount <= 0.10 THEN '1-10%'
        WHEN discount <= 0.20 THEN '11-20%'
        WHEN discount <= 0.30 THEN '21-30%'
        WHEN discount <= 0.40 THEN '31-40%'
        ELSE '41-50%'
    END                                    AS discount_bucket,
    COUNT(*)                               AS order_count,
    ROUND(AVG(discount * 100), 1)          AS avg_discount_pct,
    ROUND(SUM(sales), 2)                   AS total_sales,
    ROUND(SUM(profit), 2)                  AS total_profit,
    ROUND(AVG(profit_margin_pct), 2)       AS avg_margin_pct
FROM superstore
GROUP BY discount_bucket
ORDER BY avg_discount_pct
""")

# ── Query 5: Yearly revenue trend ────────────────────────
run_query("Q5: Yearly Revenue Trend by Quarter", """
SELECT
    year,
    quarter,
    COUNT(DISTINCT order_id)                        AS orders,
    ROUND(SUM(sales), 2)                            AS total_revenue,
    ROUND(SUM(profit), 2)                           AS total_profit,
    ROUND(AVG(profit_margin_pct), 2)                AS avg_margin_pct
FROM superstore
GROUP BY year, quarter
ORDER BY year, quarter
""")

conn.close()
print(f"\n✔  All queries complete. Database: {DB_PATH}")
