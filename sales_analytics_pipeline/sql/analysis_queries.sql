-- ============================================================
--  Sales Analytics Pipeline — SQL Analysis Queries
--  Database: PostgreSQL (also compatible with SQLite)
--  Dataset : clean_superstore.csv
-- ============================================================

-- ── TABLE CREATION (PostgreSQL) ────────────────────────────
CREATE TABLE IF NOT EXISTS superstore (
    row_id            INTEGER,
    order_id          TEXT,
    order_date        DATE,
    ship_date         DATE,
    ship_mode         TEXT,
    customer_id       TEXT,
    segment           TEXT,
    country           TEXT,
    city              TEXT,
    state             TEXT,
    postal_code       INTEGER,
    region            TEXT,
    category          TEXT,
    sub_category      TEXT,
    product_name      TEXT,
    sales             NUMERIC(12,2),
    quantity          INTEGER,
    discount          NUMERIC(4,2),
    profit            NUMERIC(12,2),
    profit_margin_pct NUMERIC(8,2),
    month_year        TEXT,
    year              INTEGER,
    month             INTEGER,
    quarter           TEXT,
    ship_lag_days     INTEGER,
    revenue_per_unit  NUMERIC(12,2),
    is_outlier        INTEGER
);

-- COPY superstore FROM '/path/to/clean_superstore.csv'
-- DELIMITER ',' CSV HEADER;


-- ── QUERY 1: Total Revenue by Region and Category ──────────
-- Shows which region-category combinations drive the most revenue
SELECT
    region,
    category,
    COUNT(DISTINCT order_id)        AS total_orders,
    SUM(quantity)                   AS units_sold,
    ROUND(SUM(sales)::NUMERIC, 2)   AS total_revenue,
    ROUND(SUM(profit)::NUMERIC, 2)  AS total_profit,
    ROUND(AVG(profit_margin_pct)::NUMERIC, 2) AS avg_margin_pct
FROM superstore
GROUP BY region, category
ORDER BY total_revenue DESC;


-- ── QUERY 2: Month-over-Month Revenue Growth (LAG) ─────────
-- Calculates MoM growth % using window function
WITH monthly_revenue AS (
    SELECT
        year,
        month,
        month_year,
        ROUND(SUM(sales)::NUMERIC, 2)  AS revenue,
        ROUND(SUM(profit)::NUMERIC, 2) AS profit
    FROM superstore
    GROUP BY year, month, month_year
    ORDER BY year, month
),
mom_growth AS (
    SELECT
        year,
        month,
        month_year,
        revenue,
        profit,
        LAG(revenue) OVER (ORDER BY year, month)   AS prev_month_revenue,
        LAG(profit)  OVER (ORDER BY year, month)   AS prev_month_profit
    FROM monthly_revenue
)
SELECT
    year,
    month,
    month_year,
    revenue,
    profit,
    prev_month_revenue,
    ROUND(
        CASE
            WHEN prev_month_revenue IS NULL OR prev_month_revenue = 0 THEN NULL
            ELSE ((revenue - prev_month_revenue) / prev_month_revenue * 100)
        END::NUMERIC, 2
    ) AS mom_revenue_growth_pct,
    ROUND(
        CASE
            WHEN prev_month_profit IS NULL OR prev_month_profit = 0 THEN NULL
            ELSE ((profit - prev_month_profit) / prev_month_profit * 100)
        END::NUMERIC, 2
    ) AS mom_profit_growth_pct
FROM mom_growth
ORDER BY year, month;


-- ── QUERY 3: Top 10 Products by Profit Margin ─────────────
SELECT
    product_name,
    category,
    sub_category,
    COUNT(*)                                   AS order_count,
    ROUND(SUM(sales)::NUMERIC, 2)              AS total_sales,
    ROUND(SUM(profit)::NUMERIC, 2)             AS total_profit,
    ROUND(AVG(profit_margin_pct)::NUMERIC, 2)  AS avg_profit_margin_pct
FROM superstore
GROUP BY product_name, category, sub_category
HAVING COUNT(*) >= 5
ORDER BY avg_profit_margin_pct DESC
LIMIT 10;


-- ── QUERY 4: Discount Impact on Profit (Correlation) ───────
-- Breaks down profit performance by discount bucket
SELECT
    CASE
        WHEN discount = 0         THEN '0% — No Discount'
        WHEN discount <= 0.10     THEN '1–10%'
        WHEN discount <= 0.20     THEN '11–20%'
        WHEN discount <= 0.30     THEN '21–30%'
        WHEN discount <= 0.40     THEN '31–40%'
        ELSE '41–50%'
    END                                         AS discount_bucket,
    COUNT(*)                                    AS order_count,
    ROUND(AVG(discount * 100)::NUMERIC, 1)      AS avg_discount_pct,
    ROUND(SUM(sales)::NUMERIC, 2)               AS total_sales,
    ROUND(SUM(profit)::NUMERIC, 2)              AS total_profit,
    ROUND(AVG(profit_margin_pct)::NUMERIC, 2)   AS avg_margin_pct,
    ROUND(
        (COUNT(*) * SUM(discount * profit_margin_pct)
            - SUM(discount) * SUM(profit_margin_pct))
        / NULLIF(
            SQRT(
                (COUNT(*) * SUM(discount * discount) - SUM(discount)^2)
                * (COUNT(*) * SUM(profit_margin_pct^2) - SUM(profit_margin_pct)^2)
            ), 0
        )::NUMERIC, 4
    )                                           AS pearson_r_discount_vs_margin
FROM superstore
GROUP BY discount_bucket
ORDER BY avg_discount_pct;


-- ── QUERY 5: Yearly Revenue Trend ────────────────────────
SELECT
    year,
    quarter,
    COUNT(DISTINCT order_id)               AS orders,
    SUM(quantity)                          AS units_sold,
    ROUND(SUM(sales)::NUMERIC, 2)          AS total_revenue,
    ROUND(SUM(profit)::NUMERIC, 2)         AS total_profit,
    ROUND(AVG(profit_margin_pct)::NUMERIC, 2) AS avg_margin_pct,
    ROUND(
        100.0 * SUM(sales)
        / SUM(SUM(sales)) OVER (PARTITION BY year)
    ::NUMERIC, 2)                          AS pct_of_year_revenue
FROM superstore
GROUP BY year, quarter
ORDER BY year, quarter;


-- ── BONUS: State-Level Performance Ranking ───────────────
WITH state_metrics AS (
    SELECT
        state,
        region,
        ROUND(SUM(sales)::NUMERIC, 2)   AS revenue,
        ROUND(SUM(profit)::NUMERIC, 2)  AS profit,
        COUNT(DISTINCT order_id)        AS orders
    FROM superstore
    GROUP BY state, region
)
SELECT
    state,
    region,
    revenue,
    profit,
    orders,
    RANK() OVER (ORDER BY revenue DESC)     AS revenue_rank,
    RANK() OVER (ORDER BY profit  DESC)     AS profit_rank
FROM state_metrics
ORDER BY revenue_rank;
