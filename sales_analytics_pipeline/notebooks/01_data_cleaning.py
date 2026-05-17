"""
Sales Analytics Pipeline — Step 1: Data Cleaning
================================================
Loads raw Superstore data, performs cleaning, feature engineering,
and saves the cleaned dataset for downstream analysis.
"""

import pandas as pd
import numpy as np
import os

# ── Paths ──────────────────────────────────────────────────────────────
RAW_PATH     = "../data/superstore_sales.csv"
CLEANED_PATH = "../data/clean_superstore.csv"

# ── 1. Load ────────────────────────────────────────────────────────────
print("=" * 55)
print("  SUPERSTORE SALES — DATA CLEANING PIPELINE")
print("=" * 55)

df = pd.read_csv(RAW_PATH)
print(f"\n✔  Loaded raw data:  {df.shape[0]:,} rows × {df.shape[1]} columns")

# ── 2. Null audit ──────────────────────────────────────────────────────
nulls = df.isnull().sum()
null_cols = nulls[nulls > 0]
if null_cols.empty:
    print("✔  No null values found")
else:
    print("\n⚠  Null values detected:")
    print(null_cols.to_string())
    df.dropna(inplace=True)
    print(f"   → Dropped rows with nulls. Remaining: {len(df):,}")

# ── 3. Parse dates ─────────────────────────────────────────────────────
df['Order Date'] = pd.to_datetime(df['Order Date'], format='%m/%d/%Y')
df['Ship Date']  = pd.to_datetime(df['Ship Date'],  format='%m/%d/%Y')
print("✔  Parsed 'Order Date' and 'Ship Date' to datetime")

# ── 4. Remove duplicate Order IDs ─────────────────────────────────────
dupe_count = df.duplicated(subset='Order ID').sum()
df.drop_duplicates(subset='Order ID', keep='first', inplace=True)
print(f"✔  Removed {dupe_count:,} duplicate Order IDs → {len(df):,} unique orders")

# ── 5. Data type coercions ─────────────────────────────────────────────
df['Sales']    = df['Sales'].astype(float).round(2)
df['Profit']   = df['Profit'].astype(float).round(2)
df['Discount'] = df['Discount'].astype(float)
df['Quantity'] = df['Quantity'].astype(int)
print("✔  Coerced numeric columns to correct dtypes")

# ── 6. Feature engineering ────────────────────────────────────────────
df['Profit Margin (%)'] = (df['Profit'] / df['Sales'] * 100).round(2)
df['Month-Year']        = df['Order Date'].dt.to_period('M').astype(str)
df['Year']              = df['Order Date'].dt.year
df['Month']             = df['Order Date'].dt.month
df['Quarter']           = 'Q' + df['Order Date'].dt.quarter.astype(str)
df['Ship Lag (days)']   = (df['Ship Date'] - df['Order Date']).dt.days
df['Revenue per Unit']  = (df['Sales'] / df['Quantity']).round(2)
print("✔  Engineered: Profit Margin, Month-Year, Year, Quarter, Ship Lag, Revenue per Unit")

# ── 7. Outlier flag (IQR method on Sales) ─────────────────────────────
Q1, Q3 = df['Sales'].quantile(0.25), df['Sales'].quantile(0.75)
IQR = Q3 - Q1
df['Is Outlier'] = ((df['Sales'] < Q1 - 3*IQR) | (df['Sales'] > Q3 + 3*IQR)).astype(int)
outlier_pct = df['Is Outlier'].mean() * 100
print(f"✔  Flagged {df['Is Outlier'].sum()} outliers ({outlier_pct:.1f}% of data) — kept for analysis")

# ── 8. Summary stats ──────────────────────────────────────────────────
print("\n── Cleaned Dataset Summary ──────────────────────────")
print(f"   Shape       : {df.shape}")
print(f"   Date range  : {df['Order Date'].min().date()} → {df['Order Date'].max().date()}")
print(f"   Total Sales : ${df['Sales'].sum():,.0f}")
print(f"   Total Profit: ${df['Profit'].sum():,.0f}")
print(f"   Avg Margin  : {df['Profit Margin (%)'].mean():.1f}%")
print(f"   Categories  : {df['Category'].nunique()} | Sub-cats: {df['Sub-Category'].nunique()}")
print(f"   States      : {df['State'].nunique()}")

# ── 9. Save ────────────────────────────────────────────────────────────
df.to_csv(CLEANED_PATH, index=False)
print(f"\n✔  Saved cleaned data → {CLEANED_PATH}")
print("=" * 55)
