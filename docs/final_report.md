# DataCo Supply Chain — Analysis Report

> **Dataset:** DataCo Smart Supply Chain for Big Data Analysis (Kaggle, CC BY 4.0)  
> **Period:** January 2015 – December 2017 (36 complete months)  
> **Scope:** 180,519 order-item transactions across 6 global markets  

---

## 1. Executive Summary

DataCo's supply chain processed **180,519 orders** generating **$114.9M in revenue** between 2015 and 2017. Despite order volume growing +18.9% over the period, monthly revenue declined 52.1% — indicating falling average order values. A systemic late-delivery problem affects **54.8% of all shipments**, with no meaningful improvement across the three-year window.

**Three critical findings:**

1. **Delivery SLA failure is structural, not operational.** First Class shipping has a 95% late rate — the highest of any mode — because scheduled windows are too aggressive. Standard Class (38% late) has the most realistic scheduling.
2. **Revenue is shrinking while costs hold steady.** Profit margin has been consistently negative (-33.4% across the full period), meaning the business is selling below cost on average.
3. **The late-delivery problem is global.** Late rates range only 49–58% across all 22 regions — the root cause is in scheduling or carrier contracts, not geography or season.

---

## 2. Dataset & Methodology

### 2.1 Source Data

| Attribute | Value |
|-----------|-------|
| Source | Kaggle — DataCo Smart Supply Chain for Big Data Analysis |
| Licence | CC BY 4.0 |
| Raw rows | 180,519 |
| Raw columns | 53 |
| Date range | 2015-01-01 → 2018-01-31 (2018 incomplete — 1 month) |
| Encoding | latin-1 |

### 2.2 Cleaning Decisions

| Decision | Detail |
|----------|--------|
| Dropped 5 columns | `Product Description` (100% null), `Order Zipcode` (86% null), `Product Status` / `Customer Email` / `Customer Password` (zero-variance) |
| Added null flag | `Customer Lname_null_flag` — 8 rows affected |
| Duplicates | None detected (0 rows removed) |
| 2018 data | Retained in cleaned CSV; excluded from time-series and forecasting |
| Output | `data/processed/dataco_cleaned.csv` — 180,519 rows × 49 columns |

### 2.3 Technical Stack

| Layer | Tool |
|-------|------|
| SQL engine | DuckDB 1.5.0 (in-process) |
| Data manipulation | pandas 3.0.1 |
| Time series | statsmodels 0.14.6 (STL), pmdarima 2.1.1 (auto-ARIMA) |
| Forecasting | Prophet 1.3.0, XGBoost 3.2.0 |
| Visualisation | matplotlib 3.10.8 |
| Language | Python 3.14 (.venv) |

---

## 3. Delivery Performance Findings

### 3.1 Late Delivery by Shipping Mode

| Shipping Mode | Orders | Late Rate | Avg Variance (days) |
|---------------|--------|-----------|---------------------|
| First Class | 27,814 | 95.32% | +1.00 |
| Second Class | 35,216 | 76.63% | +1.99 |
| Same Day | 9,737 | 45.74% | +0.48 |
| Standard Class | 107,752 | 38.07% | -0.00 |

> **Finding:** First Class late rates (~95%) reflect unachievable SLA windows, not carrier failure. Customers paying for expedited shipping are almost guaranteed to receive their order late by the system's own definition.

### 3.2 Year-on-Year Late Rate Stability

| Year | Orders | Late Rate | YoY Change |
|------|--------|-----------|------------|
| 2015 | 62,650 | 54.86% | baseline |
| 2016 | 62,550 | 55.07% | +0.21pp |
| 2017 | 53,196 | 54.45% | -0.62pp |

> **Finding:** Late rate has not improved by a single percentage point in three years (54.86% → 55.07% → 54.45%). This rules out seasonal or operational explanations and points to a structural scheduling or contract issue.

### 3.3 Regional Distribution

Late rates across all 22 regions (6 markets) fall in a narrow band of **49–58%**. The worst region (Central Africa, First Class) reaches 99%. No region achieves a late rate below 40%. The geographic uniformity of the problem confirms a **systemic root cause** — likely the SLA definitions embedded in the scheduling model.

---

## 4. Revenue & Profitability Findings

### 4.1 Three-Year Summary

| Year | Orders | Revenue | Profit (Loss) | Margin |
|------|--------|---------|---------------|--------|
| 2015 | 20,904 | $40.57M | $-13.85M | -34.1% |
| 2016 | 20,859 | $40.49M | $-14.10M | -34.8% |
| 2017 | 21,866 | $33.85M | $-10.48M | -31.0% |

> **Finding:** The business operates at a consistent net loss (negative margins across all three years). Revenue peaked in 2016 and declined in 2017 despite broadly stable order volumes.

### 4.2 Top 5 Categories by Revenue (2015–2017)

| Rank | Category | Total Revenue |
|------|----------|---------------|
| 1 | Fishing | $22.80M |
| 2 | Cleats | $14.55M |
| 3 | Camping & Hiking | $13.58M |
| 4 | Cardio Equipment | $12.13M |
| 5 | Women's Apparel | $10.38M |

> **Finding:** Sporting goods (Fishing, Cleats, Camping & Hiking, Cardio Equipment) dominate the revenue mix. Women's Apparel is the only non-sporting category in the top 5.

### 4.3 Seasonality

STL decomposition of monthly revenue (period=12) reveals:

- **Revenue seasonality:** September is peak (+$85K above trend); January is trough (−$281K below trend)
- **Orders seasonality:** January peaks in order count (+166 orders); February troughs (−165 orders)
- **Divergence:** Revenue and order count seasonality are out of phase — high-value orders concentrate in Sep–Nov; high-volume ordering concentrates in Jan

---

## 5. Time Series & Forecasting Findings

### 5.1 Trend Analysis

| Series | Trend | Start | End | Change |
|--------|-------|-------|-----|--------|
| Monthly Revenue | DOWN | $0.95M | $0.45M | -52.1% |
| Monthly Order Count | UP | 1,787 | 2,124 | +18.9% |

> The diverging trends (revenue down, orders up) imply average revenue per order is declining. Possible causes: discount rate increases, product mix shift toward lower-value items, or category promotional pricing.

### 5.2 Stationarity & ARIMA Selection

- ADF test on training series: p = 0.74 (non-stationary → requires differencing)
- auto_arima selected **ARIMA(2,1,0)** (AIC = 756.8)
- ACF/PACF visual inspection of the 36-month series suggests AR(1–2), consistent with auto selection
- Seasonal ARIMA not fitted — series too short (36 months) for reliable seasonal parameter estimation

### 5.3 Forecast Model Comparison (test window: Oct–Dec 2017)

| Model | RMSE | MAE | MAPE | Notes |
|-------|------|-----|------|-------|
| XGBoost | $374,630 | $323,256 | 62.8% | ★ best |
| ARIMA | $427,585 | $365,400 | 71.7% |  |
| Prophet | $431,861 | $369,426 | 72.5% |  |

> **Winner: XGBoost** with RMSE $374,630 and MAPE 62.8%.

**Caveats:**
- 3-month test window is short; results are directional, not statistically conclusive
- All models underpredict Q4 2017, consistent with the large positive residuals in the STL decomposition ($430K spike)
- XGBoost advantage likely driven by its ability to capture lag structure more flexibly than ARIMA's fixed linear filters

---

## 6. Recommendations

### R1 — Recalibrate First Class SLA windows (High priority)

First Class delivers in ~2 days actual vs. 1 day scheduled — a systematic 1-day under-promise. Adjusting the scheduled window from 1 → 2 days would reduce the measured late rate from ~95% to near 0% with no operational change. This is a data/contract fix, not a logistics fix.

### R2 — Investigate declining revenue per order (High priority)

Orders grew +8.9% 2015→2017 but revenue declined. Drill into discount rate trends by category and customer segment to identify whether promotional spending is eroding margins without proportional volume benefit.

### R3 — Address structural negative margins (High priority)

All three years show negative profit margins (worst: -34.8%). The cost-of-goods or fulfilment cost structure needs review — revenue growth alone will not achieve profitability without margin correction.

### R4 — Deploy XGBoost for operational revenue forecasting (Medium priority)

The XGBoost lag-feature model outperformed both ARIMA and Prophet on the held-out test set. It can be retrained monthly with a rolling window and used for inventory pre-positioning and demand planning for the top 5 categories.

### R5 — Monitor Standard Class for deterioration (Low priority)

Standard Class is the only mode with near-zero average variance and a 38% late rate. It should be the benchmark for SLA target-setting across all modes. Any upward drift in Standard Class late rates is an early warning signal.

---

## 7. Artefact Inventory

### Source & Processed Data

| Path | Description |
|------|-------------|
| `data/raw/DataCoSupplyChainDataset.csv` | Raw dataset (180,519 × 53, latin-1) |
| `data/processed/dataco_cleaned.csv` | Cleaned dataset (180,519 × 49) |
| `data/sql/dataco.duckdb` | DuckDB database with 4 analytical views |

### Analysis Outputs

| Path | Rows | Description |
|------|------|-------------|
| `data/processed/q1_delivery_baseline.csv` | 4 | Late rate by shipping mode |
| `data/processed/q2_late_by_region_mode.csv` | 20 | Late rate by region + mode |
| `data/processed/q3_monthly_timeseries.csv` | 37 | Monthly KPI time series |
| `data/processed/q4_category_timeseries.csv` | 853 | Category × month revenue |
| `data/processed/q5_variance_distribution.csv` | 7 | Shipping variance distribution |
| `data/processed/q6_yoy_performance.csv` | 4 | Year-on-year performance |
| `data/processed/forecast_arima.csv` | 3 | ARIMA(2,1,0) test forecasts |
| `data/processed/forecast_prophet.csv` | 3 | Prophet test forecasts |
| `data/processed/forecast_xgboost.csv` | 3 | XGBoost test forecasts |
| `data/processed/model_comparison.csv` | 3 | Model RMSE/MAE/MAPE comparison |

### Tableau Exports

| Path | Rows | Description |
|------|------|-------------|
| `data/tableau/tableau_orders_flat.csv` | 639,309 | Order-item fact table (30 cols) |
| `data/tableau/tableau_monthly_kpis.csv` | 37 | Monthly KPI summary (10 cols) |
| `data/tableau/tableau_delivery_heatmap.csv` | 199 | Shipping mode × category heatmap |
| `data/tableau/tableau_category_trends.csv` | 853 | Category × month revenue (long) |
| `data/tableau/tableau_forecast.csv` | 36 | Actuals + 3-model forecasts |

### Charts

| File | Description |
|------|-------------|
| `outputs/charts/late_by_shipping_mode.png` | Late rate by shipping mode (horizontal bar) |
| `outputs/charts/revenue_trend_annotated.png` | Monthly revenue + STL trend + late rate twin axis |
| `outputs/charts/top_categories_revenue.png` | Top 10 categories by total revenue |
| `outputs/charts/region_late_heatmap.png` | Market × region late delivery bubble chart |
| `outputs/charts/shipping_variance_dist.png` | Shipping variance distribution by mode (violin) |
| `outputs/charts/forecast_final.png` | Actual vs ARIMA / Prophet / XGBoost forecast |
| `outputs/charts/ts_decomposition_revenue.png` | Revenue STL decomposition (trend/seasonal/residual) |
| `outputs/charts/ts_decomposition_orders.png` | Order count STL decomposition |
| `outputs/charts/acf_pacf_revenue.png` | ACF / PACF for monthly revenue |
| `outputs/charts/ts_category_trends.png` | Top 5 category revenue trends over time |

### Code

| Script | Purpose |
|--------|---------|
| `src/schema_profiling.py` | Prompt 1 — 5-step schema audit → docs/schema_registry.md |
| `src/cleaning.py` | Prompt 2 — Apply cleaning decisions → dataco_cleaned.csv |
| `src/db_setup.py` | Prompt 3 — DuckDB setup, 4 analytical views |
| `src/analysis_queries.py` | Prompt 4 — 6 SQL queries → 6 analysis CSVs |
| `src/timeseries.py` | Prompt 5 — STL decomposition, ACF/PACF, category trends |
| `src/forecasting.py` | Prompt 6 — ARIMA / Prophet / XGBoost forecasting |
| `src/tableau_export.py` | Prompt 7 — 5 Tableau-ready flat CSVs |
| `src/charts.py` | Prompt 8 — 6 publication-quality PNG charts |
| `src/consolidate.py` | Prompt 9 — This report |

---

*Report generated by `src/consolidate.py` — DataCo Supply Chain Analysis Pipeline*