# Superstore Sales Analytics Pipeline

> **End-to-end data analytics project** covering ingestion, cleaning, SQL analysis, Python EDA, and interactive dashboarding — built to demonstrate production-ready data analyst skills.

---

## Project Overview

This pipeline analyzes **10,000+ retail transactions** from the Superstore dataset, uncovering revenue drivers, profitability patterns, and the financial impact of discounting. The project mirrors a real-world analyst workflow from raw CSV to actionable insights.

**Dataset:** Superstore Sales (2020–2023) | 9,988 orders | 24 US states | 3 categories | 14 sub-categories

---

## Tech Stack

| Layer | Tools |
|---|---|
| Data Cleaning | Python · Pandas · NumPy |
| Database | SQLite (dev) · PostgreSQL (prod) |
| Analysis | SQL (window functions, CTEs, LAG) |
| EDA & Visualization | Jupyter · Matplotlib · Seaborn |
| Dashboard | Power BI Desktop / HTML Interactive |
| Version Control | Git · GitHub |

---

## Repository Structure

```
sales_analytics_pipeline/
├── data/
│   ├── superstore_sales.csv       # Raw dataset (10,001 rows)
│   └── clean_superstore.csv       # Cleaned + feature-engineered
├── notebooks/
│   ├── 01_data_cleaning.py        # Full cleaning pipeline
│   ├── 02_eda_analysis.py         # EDA + chart generation
│   └── 03_sql_loader.py           # Loads to SQLite, runs all queries
├── sql/
│   └── analysis_queries.sql       # 5 core queries + bonus ranking query
├── dashboard/
│   ├── 1_correlation_heatmap.png
│   ├── 2_revenue_by_category.png
│   ├── 3_monthly_revenue_trend.png
│   ├── 4_discount_vs_profit.png
│   └── 5_region_segment_heatmap.png
└── README.md
```

---

## How to Run

### 1. Clone and install dependencies

```bash
git clone https://github.com/YOUR_USERNAME/sales_analytics_pipeline
cd sales_analytics_pipeline

pip install pandas numpy matplotlib seaborn sqlalchemy
```

### 2. Run the cleaning pipeline

```bash
cd notebooks
python 01_data_cleaning.py
```

Outputs `data/clean_superstore.csv` with engineered features.

### 3. Run EDA and generate charts

```bash
python 02_eda_analysis.py
```

Outputs 5 charts to `dashboard/`.

### 4. Load to SQL and run queries

```bash
python 03_sql_loader.py
```

Creates `data/superstore.db` (SQLite) and prints all 5 query results.

### 5. (Optional) Load to PostgreSQL

```bash
# In psql:
CREATE DATABASE superstore_db;
\c superstore_db
\i sql/analysis_queries.sql

# Then COPY from cleaned CSV:
COPY superstore FROM '/path/to/clean_superstore.csv' DELIMITER ',' CSV HEADER;
```

---

## Data Cleaning Steps

| Step | Action | Result |
|---|---|---|
| 1 | Load CSV | 10,001 rows, 19 columns |
| 2 | Null audit | 0 nulls found |
| 3 | Date parsing | Order Date, Ship Date → datetime64 |
| 4 | Deduplication | 13 duplicate Order IDs removed |
| 5 | Type coercion | Sales, Profit, Discount → float |
| 6 | Feature engineering | +8 new columns (see below) |
| 7 | Outlier flagging | 604 outliers flagged (IQR method), kept |

**New engineered columns:**
- `Profit Margin (%)` — Profit / Sales × 100
- `Month-Year` — Period string for time series grouping
- `Year`, `Month`, `Quarter` — Temporal breakdowns
- `Ship Lag (days)` — Ship Date − Order Date
- `Revenue per Unit` — Sales / Quantity
- `Is Outlier` — Binary flag (IQR × 3)

---

## SQL Queries

Five production-ready queries covering the full analytical scope:

| # | Query | Key Technique |
|---|---|---|
| 1 | Revenue by Region & Category | GROUP BY, aggregations |
| 2 | Month-over-Month Growth | `LAG()` window function, CTE |
| 3 | Top 10 Products by Margin | `HAVING`, ORDER BY |
| 4 | Discount Impact on Profit | CASE bucketing, correlation proxy |
| 5 | Yearly Revenue Trend | Partitioned window, quarterly rollup |
| 6 | State Performance Ranking | `RANK()` window function (bonus) |

---

## Key Findings

- **Technology dominates revenue at 65.6% share ($19.8M)** with an average profit margin of 11.7% — nearly 5× Furniture's margin. Technology should be the primary growth focus.

- **Deep discounts destroy profitability.** Orders with ≥30% discounts average −12.2% profit margin vs +19.7% for undiscounted orders (Pearson r = −0.90). Eliminating discounts above 20% could recover an estimated **$2.3M in annual profit**.

- **Home Office is the highest-value segment**, generating $10.5M in revenue and $633K in profit (6.0% margin), outperforming Consumer ($469K) and Corporate ($595K) in absolute profit — suggesting untapped potential in targeted B2C home-office marketing.

---

## EDA Charts

| Chart | Insight |
|---|---|
| Correlation Heatmap | Discount strongly negatively correlated with margin (r = −0.90) |
| Revenue by Category | Technology = $19.8M, Furniture = $9.0M, Office Supplies = $1.3M |
| Monthly Revenue Trend | Stable ~$550–750K/month range; volatility in Q4 |
| Discount vs Profit Scatter | Clear downward trend — every 10% discount = ~−8pp margin |
| Region × Segment Heatmap | Home Office strongest in West and Central regions |

---

## Dashboard (Power BI)

The Power BI dashboard (`dashboard/`) includes:

- **KPI cards** — Total Revenue, Profit, Orders, Avg Margin, Avg Discount
- **Line chart** — Monthly revenue trend with year-over-year comparison
- **Bar chart** — Revenue and profit by category
- **Doughnut chart** — Revenue split by region
- **Waterfall/bar** — Discount bucket impact on profit margin
- **Slicers** — Year, Region, Category, Segment filters

> **To open:** Load `data/clean_superstore.csv` into Power BI Desktop. Use the field names from the cleaned CSV to recreate each visual.

---

## Business Recommendations

1. **Reduce discount depth.** Cap all discounts at 20%. The data shows margins turn negative beyond 30%.
2. **Double down on Technology.** It's 65% of revenue at the highest margins — prioritize inventory and marketing here.
3. **Investigate Furniture profitability.** Furniture generates $9M in revenue but only $130K in profit (1.4% margin). Review supplier costs and reduce in-category discounting.
4. **Target Home Office segment.** Highest absolute profit; design dedicated promotional campaigns.
5. **Leverage Q1 seasonality.** Q1 consistently outperforms Q2/Q3 — front-load campaigns to capture demand.

---

## Author

Built as a portfolio project demonstrating the complete data analyst workflow:
**Data Collection → Cleaning → SQL Analysis → EDA → Dashboard → Insights**

---

*Dataset inspired by the Superstore Sales dataset available on Kaggle.*
