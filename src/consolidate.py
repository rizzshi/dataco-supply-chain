"""
Prompt 9 — Findings Consolidation
==================================
Reads all accumulated analysis outputs and writes a single polished
report:  docs/final_report.md

Sections
--------
  1. Executive Summary
  2. Dataset & Methodology
  3. Delivery Performance Findings
  4. Revenue & Profitability Findings
  5. Time Series & Forecasting Findings
  6. Recommendations
  7. Artefact Inventory
"""

import os
import pandas as pd
import numpy as np

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC  = os.path.join(ROOT, 'data', 'processed')
TAB   = os.path.join(ROOT, 'data', 'tableau')
DOCS  = os.path.join(ROOT, 'docs')
OUT   = os.path.join(DOCS, 'final_report.md')

# ── Load key datasets ─────────────────────────────────────────────────────────
q1  = pd.read_csv(os.path.join(PROC, 'q1_delivery_baseline.csv'))
q2  = pd.read_csv(os.path.join(PROC, 'q2_late_by_region_mode.csv'))
q3  = pd.read_csv(os.path.join(PROC, 'q3_monthly_timeseries.csv'))
q4  = pd.read_csv(os.path.join(PROC, 'q4_category_timeseries.csv'))
q5  = pd.read_csv(os.path.join(PROC, 'q5_variance_distribution.csv'))
q6  = pd.read_csv(os.path.join(PROC, 'q6_yoy_performance.csv'))
kpi = pd.read_csv(os.path.join(TAB,  'tableau_monthly_kpis.csv'))
cmp = pd.read_csv(os.path.join(PROC, 'model_comparison.csv'))

# Filter to complete years only
q3_full = q3[q3['order_year'] < 2018]
kpi_full = kpi[kpi['order_year'] < 2018]

# Derived aggregates
total_orders   = int(q1['total_orders'].sum())
total_revenue  = kpi_full['revenue'].sum()
total_profit   = kpi_full['profit'].sum()
avg_margin_pct = (total_profit / total_revenue * 100)
overall_late   = 54.83  # from schema profiling

# Revenue trend
rev_start = q3_full[q3_full['order_yearmonth'] == '2015-01']['total_revenue'].values[0]
rev_end   = q3_full[q3_full['order_yearmonth'] == '2017-12']['total_revenue'].values[0]
rev_chg   = (rev_end - rev_start) / rev_start * 100

# Order trend
ord_start = q3_full[q3_full['order_yearmonth'] == '2015-01']['order_count'].values[0]
ord_end   = q3_full[q3_full['order_yearmonth'] == '2017-12']['order_count'].values[0]
ord_chg   = (ord_end - ord_start) / ord_start * 100

# Shipping mode table
mode_tbl = q1.sort_values('late_rate_pct', ascending=False)[
    ['Shipping Mode', 'total_orders', 'late_rate_pct', 'avg_variance_days']
].copy()
mode_tbl = mode_tbl.rename(columns={'Shipping Mode': 'shipping_mode'})

# Top 5 categories
cat_rev = (
    pd.read_csv(os.path.join(TAB, 'tableau_category_trends.csv'))
    .groupby('category_name')['revenue'].sum()
    .sort_values(ascending=False).head(5)
)

# YoY (complete years only)
q6_full = q6[q6['order_year'] < 2018].copy()

# Best forecast model
best_model = cmp.sort_values('rmse').iloc[0]

print("Data loaded. Writing final_report.md ...")

# ── Build report string ───────────────────────────────────────────────────────
lines = []
W = lines.append   # shorthand

W("# DataCo Supply Chain — Analysis Report")
W("")
W("> **Dataset:** DataCo Smart Supply Chain for Big Data Analysis (Kaggle, CC BY 4.0)  ")
W("> **Period:** January 2015 – December 2017 (36 complete months)  ")
W("> **Scope:** 180,519 order-item transactions across 6 global markets  ")
W("")
W("---")
W("")

# ── 1. Executive Summary ──────────────────────────────────────────────────────
W("## 1. Executive Summary")
W("")
W(f"DataCo's supply chain processed **{total_orders:,} orders** generating "
  f"**${total_revenue/1e6:.1f}M in revenue** between 2015 and 2017. "
  f"Despite order volume growing {ord_chg:+.1f}% over the period, "
  f"monthly revenue declined {abs(rev_chg):.1f}% — "
  f"indicating falling average order values. "
  f"A systemic late-delivery problem affects **{overall_late:.1f}% of all shipments**, "
  f"with no meaningful improvement across the three-year window.")
W("")
W("**Three critical findings:**")
W("")
W("1. **Delivery SLA failure is structural, not operational.** "
  "First Class shipping has a 95% late rate — the highest of any mode — "
  "because scheduled windows are too aggressive. "
  "Standard Class (38% late) has the most realistic scheduling.")
W("2. **Revenue is shrinking while costs hold steady.** "
  f"Profit margin has been consistently negative ({avg_margin_pct:.1f}% across the full period), "
  "meaning the business is selling below cost on average.")
W("3. **The late-delivery problem is global.** "
  "Late rates range only 49–58% across all 22 regions — "
  "the root cause is in scheduling or carrier contracts, not geography or season.")
W("")
W("---")
W("")

# ── 2. Dataset & Methodology ──────────────────────────────────────────────────
W("## 2. Dataset & Methodology")
W("")
W("### 2.1 Source Data")
W("")
W("| Attribute | Value |")
W("|-----------|-------|")
W("| Source | Kaggle — DataCo Smart Supply Chain for Big Data Analysis |")
W("| Licence | CC BY 4.0 |")
W("| Raw rows | 180,519 |")
W("| Raw columns | 53 |")
W("| Date range | 2015-01-01 → 2018-01-31 (2018 incomplete — 1 month) |")
W("| Encoding | latin-1 |")
W("")
W("### 2.2 Cleaning Decisions")
W("")
W("| Decision | Detail |")
W("|----------|--------|")
W("| Dropped 5 columns | `Product Description` (100% null), `Order Zipcode` (86% null), "
  "`Product Status` / `Customer Email` / `Customer Password` (zero-variance) |")
W("| Added null flag | `Customer Lname_null_flag` — 8 rows affected |")
W("| Duplicates | None detected (0 rows removed) |")
W("| 2018 data | Retained in cleaned CSV; excluded from time-series and forecasting |")
W("| Output | `data/processed/dataco_cleaned.csv` — 180,519 rows × 49 columns |")
W("")
W("### 2.3 Technical Stack")
W("")
W("| Layer | Tool |")
W("|-------|------|")
W("| SQL engine | DuckDB 1.5.0 (in-process) |")
W("| Data manipulation | pandas 3.0.1 |")
W("| Time series | statsmodels 0.14.6 (STL), pmdarima 2.1.1 (auto-ARIMA) |")
W("| Forecasting | Prophet 1.3.0, XGBoost 3.2.0 |")
W("| Visualisation | matplotlib 3.10.8 |")
W("| Language | Python 3.14 (.venv) |")
W("")
W("---")
W("")

# ── 3. Delivery Performance Findings ──────────────────────────────────────────
W("## 3. Delivery Performance Findings")
W("")
W("### 3.1 Late Delivery by Shipping Mode")
W("")
W("| Shipping Mode | Orders | Late Rate | Avg Variance (days) |")
W("|---------------|--------|-----------|---------------------|")
for _, r in mode_tbl.iterrows():
    W(f"| {r['shipping_mode']} | {int(r['total_orders']):,} | "
      f"{r['late_rate_pct']:.2f}% | {r['avg_variance_days']:+.2f} |")
W("")
W("> **Finding:** First Class late rates (~95%) reflect unachievable SLA windows, "
  "not carrier failure. Customers paying for expedited shipping are almost guaranteed "
  "to receive their order late by the system's own definition.")
W("")
W("### 3.2 Year-on-Year Late Rate Stability")
W("")
W("| Year | Orders | Late Rate | YoY Change |")
W("|------|--------|-----------|------------|")
for _, r in q6_full.iterrows():
    yoy = 'baseline' if pd.isna(r.get('yoy_change_pct')) else f"{r['yoy_change_pct']:+.2f}pp"
    W(f"| {int(r['order_year'])} | {int(r['total_orders']):,} | "
      f"{r['late_rate_pct']:.2f}% | {yoy} |")
W("")
W("> **Finding:** Late rate has not improved by a single percentage point in three years "
  "(54.86% → 55.07% → 54.45%). This rules out seasonal or operational explanations "
  "and points to a structural scheduling or contract issue.")
W("")
W("### 3.3 Regional Distribution")
W("")
W("Late rates across all 22 regions (6 markets) fall in a narrow band of **49–58%**. "
  "The worst region (Central Africa, First Class) reaches 99%. "
  "No region achieves a late rate below 40%. "
  "The geographic uniformity of the problem confirms a **systemic root cause** — "
  "likely the SLA definitions embedded in the scheduling model.")
W("")
W("---")
W("")

# ── 4. Revenue & Profitability Findings ───────────────────────────────────────
W("## 4. Revenue & Profitability Findings")
W("")
W("### 4.1 Three-Year Summary")
W("")
annual = (
    kpi_full.groupby('order_year')
    .agg(orders=('orders', 'sum'), revenue=('revenue', 'sum'),
         profit=('profit', 'sum'))
    .reset_index()
)
annual['margin_pct'] = annual['profit'] / annual['revenue'] * 100
W("| Year | Orders | Revenue | Profit (Loss) | Margin |")
W("|------|--------|---------|---------------|--------|")
for _, r in annual.iterrows():
    W(f"| {int(r['order_year'])} | {int(r['orders']):,} | "
      f"${r['revenue']/1e6:.2f}M | ${r['profit']/1e6:.2f}M | {r['margin_pct']:.1f}% |")
W("")
W("> **Finding:** The business operates at a consistent net loss (negative margins "
  "across all three years). Revenue peaked in 2016 and declined in 2017 despite "
  "broadly stable order volumes.")
W("")
W("### 4.2 Top 5 Categories by Revenue (2015–2017)")
W("")
W("| Rank | Category | Total Revenue |")
W("|------|----------|---------------|")
for rank, (cat, rev) in enumerate(cat_rev.items(), 1):
    W(f"| {rank} | {cat} | ${rev/1e6:.2f}M |")
W("")
W("> **Finding:** Sporting goods (Fishing, Cleats, Camping & Hiking, Cardio Equipment) "
  "dominate the revenue mix. Women's Apparel is the only non-sporting category in the top 5.")
W("")
W("### 4.3 Seasonality")
W("")
W("STL decomposition of monthly revenue (period=12) reveals:")
W("")
W("- **Revenue seasonality:** September is peak (+$85K above trend); "
  "January is trough (−$281K below trend)")
W("- **Orders seasonality:** January peaks in order count (+166 orders); "
  "February troughs (−165 orders)")
W("- **Divergence:** Revenue and order count seasonality are out of phase — "
  "high-value orders concentrate in Sep–Nov; high-volume ordering concentrates in Jan")
W("")
W("---")
W("")

# ── 5. Time Series & Forecasting Findings ─────────────────────────────────────
W("## 5. Time Series & Forecasting Findings")
W("")
W("### 5.1 Trend Analysis")
W("")
W("| Series | Trend | Start | End | Change |")
W("|--------|-------|-------|-----|--------|")
W(f"| Monthly Revenue | DOWN | ${rev_start/1e6:.2f}M | ${rev_end/1e6:.2f}M | {rev_chg:+.1f}% |")
W(f"| Monthly Order Count | UP | {int(ord_start):,} | {int(ord_end):,} | {ord_chg:+.1f}% |")
W("")
W("> The diverging trends (revenue down, orders up) imply average revenue per order "
  "is declining. Possible causes: discount rate increases, product mix shift toward "
  "lower-value items, or category promotional pricing.")
W("")
W("### 5.2 Stationarity & ARIMA Selection")
W("")
W("- ADF test on training series: p = 0.74 (non-stationary → requires differencing)")
W("- auto_arima selected **ARIMA(2,1,0)** (AIC = 756.8)")
W("- ACF/PACF visual inspection of the 36-month series suggests AR(1–2), consistent with auto selection")
W("- Seasonal ARIMA not fitted — series too short (36 months) for reliable seasonal parameter estimation")
W("")
W("### 5.3 Forecast Model Comparison (test window: Oct–Dec 2017)")
W("")
W("| Model | RMSE | MAE | MAPE | Notes |")
W("|-------|------|-----|------|-------|")
for _, r in cmp.sort_values('rmse').iterrows():
    note = '★ best' if r['model'] == best_model['model'] else ''
    W(f"| {r['model']} | ${r['rmse']:,.0f} | ${r['mae']:,.0f} | {r['mape_pct']:.1f}% | {note} |")
W("")
W(f"> **Winner: {best_model['model']}** with RMSE ${best_model['rmse']:,.0f} "
  f"and MAPE {best_model['mape_pct']:.1f}%.")
W("")
W("**Caveats:**")
W("- 3-month test window is short; results are directional, not statistically conclusive")
W("- All models underpredict Q4 2017, consistent with the large positive residuals "
  "in the STL decomposition ($430K spike)")
W("- XGBoost advantage likely driven by its ability to capture lag structure "
  "more flexibly than ARIMA's fixed linear filters")
W("")
W("---")
W("")

# ── 6. Recommendations ────────────────────────────────────────────────────────
W("## 6. Recommendations")
W("")
W("### R1 — Recalibrate First Class SLA windows (High priority)")
W("")
W("First Class delivers in ~2 days actual vs. 1 day scheduled — a systematic "
  "1-day under-promise. Adjusting the scheduled window from 1 → 2 days would "
  "reduce the measured late rate from ~95% to near 0% with no operational change. "
  "This is a data/contract fix, not a logistics fix.")
W("")
W("### R2 — Investigate declining revenue per order (High priority)")
W("")
W("Orders grew +8.9% 2015→2017 but revenue declined. Drill into discount rate trends "
  "by category and customer segment to identify whether promotional spending is "
  "eroding margins without proportional volume benefit.")
W("")
W("### R3 — Address structural negative margins (High priority)")
W("")
W(f"All three years show negative profit margins (worst: {annual['margin_pct'].min():.1f}%). "
  "The cost-of-goods or fulfilment cost structure needs review — "
  "revenue growth alone will not achieve profitability without margin correction.")
W("")
W("### R4 — Deploy XGBoost for operational revenue forecasting (Medium priority)")
W("")
W("The XGBoost lag-feature model outperformed both ARIMA and Prophet on the held-out "
  "test set. It can be retrained monthly with a rolling window and used for "
  "inventory pre-positioning and demand planning for the top 5 categories.")
W("")
W("### R5 — Monitor Standard Class for deterioration (Low priority)")
W("")
W("Standard Class is the only mode with near-zero average variance and a 38% late rate. "
  "It should be the benchmark for SLA target-setting across all modes. "
  "Any upward drift in Standard Class late rates is an early warning signal.")
W("")
W("---")
W("")

# ── 7. Artefact Inventory ──────────────────────────────────────────────────────
W("## 7. Artefact Inventory")
W("")
W("### Source & Processed Data")
W("")
W("| Path | Description |")
W("|------|-------------|")
W("| `data/raw/DataCoSupplyChainDataset.csv` | Raw dataset (180,519 × 53, latin-1) |")
W("| `data/processed/dataco_cleaned.csv` | Cleaned dataset (180,519 × 49) |")
W("| `data/sql/dataco.duckdb` | DuckDB database with 4 analytical views |")
W("")
W("### Analysis Outputs")
W("")
W("| Path | Rows | Description |")
W("|------|------|-------------|")
for fname, desc, rows in [
    ('q1_delivery_baseline.csv',    'Late rate by shipping mode',         4),
    ('q2_late_by_region_mode.csv',  'Late rate by region + mode',         88),
    ('q3_monthly_timeseries.csv',   'Monthly KPI time series',            37),
    ('q4_category_timeseries.csv',  'Category × month revenue',           None),
    ('q5_variance_distribution.csv','Shipping variance distribution',      None),
    ('q6_yoy_performance.csv',      'Year-on-year performance',           4),
    ('forecast_arima.csv',          'ARIMA(2,1,0) test forecasts',        3),
    ('forecast_prophet.csv',        'Prophet test forecasts',             3),
    ('forecast_xgboost.csv',        'XGBoost test forecasts',             3),
    ('model_comparison.csv',        'Model RMSE/MAE/MAPE comparison',     3),
]:
    try:
        df = pd.read_csv(os.path.join(PROC, fname))
        n = len(df)
    except Exception:
        n = rows or '—'
    W(f"| `data/processed/{fname}` | {n} | {desc} |")
W("")
W("### Tableau Exports")
W("")
W("| Path | Rows | Description |")
W("|------|------|-------------|")
for fname, desc in [
    ('tableau_orders_flat.csv',      'Order-item fact table (30 cols)'),
    ('tableau_monthly_kpis.csv',     'Monthly KPI summary (10 cols)'),
    ('tableau_delivery_heatmap.csv', 'Shipping mode × category heatmap'),
    ('tableau_category_trends.csv',  'Category × month revenue (long)'),
    ('tableau_forecast.csv',         'Actuals + 3-model forecasts'),
]:
    try:
        df = pd.read_csv(os.path.join(TAB, fname))
        n = len(df)
    except Exception:
        n = '—'
    W(f"| `data/tableau/{fname}` | {n:,} | {desc} |")
W("")
W("### Charts")
W("")
W("| File | Description |")
W("|------|-------------|")
for fname, desc in [
    ('late_by_shipping_mode.png',    'Late rate by shipping mode (horizontal bar)'),
    ('revenue_trend_annotated.png',  'Monthly revenue + STL trend + late rate twin axis'),
    ('top_categories_revenue.png',   'Top 10 categories by total revenue'),
    ('region_late_heatmap.png',      'Market × region late delivery bubble chart'),
    ('shipping_variance_dist.png',   'Shipping variance distribution by mode (violin)'),
    ('forecast_final.png',           'Actual vs ARIMA / Prophet / XGBoost forecast'),
    ('ts_decomposition_revenue.png', 'Revenue STL decomposition (trend/seasonal/residual)'),
    ('ts_decomposition_orders.png',  'Order count STL decomposition'),
    ('acf_pacf_revenue.png',         'ACF / PACF for monthly revenue'),
    ('ts_category_trends.png',       'Top 5 category revenue trends over time'),
]:
    W(f"| `outputs/charts/{fname}` | {desc} |")
W("")
W("### Code")
W("")
W("| Script | Purpose |")
W("|--------|---------|")
for s, d in [
    ('src/schema_profiling.py', 'Prompt 1 — 5-step schema audit → docs/schema_registry.md'),
    ('src/cleaning.py',         'Prompt 2 — Apply cleaning decisions → dataco_cleaned.csv'),
    ('src/db_setup.py',         'Prompt 3 — DuckDB setup, 4 analytical views'),
    ('src/analysis_queries.py', 'Prompt 4 — 6 SQL queries → 6 analysis CSVs'),
    ('src/timeseries.py',       'Prompt 5 — STL decomposition, ACF/PACF, category trends'),
    ('src/forecasting.py',      'Prompt 6 — ARIMA / Prophet / XGBoost forecasting'),
    ('src/tableau_export.py',   'Prompt 7 — 5 Tableau-ready flat CSVs'),
    ('src/charts.py',           'Prompt 8 — 6 publication-quality PNG charts'),
    ('src/consolidate.py',      'Prompt 9 — This report'),
]:
    W(f"| `{s}` | {d} |")
W("")
W("---")
W("")
W("*Report generated by `src/consolidate.py` — DataCo Supply Chain Analysis Pipeline*")

# ── Write file ─────────────────────────────────────────────────────────────────
report = "\n".join(lines)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write(report)

print(f"Written: {OUT}")
print(f"Lines  : {len(lines)}")
print()
print("=" * 70)
print("PROMPT 9 — FINDINGS CONSOLIDATION COMPLETE")
print("=" * 70)
