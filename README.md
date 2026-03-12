# DataCo Supply Chain — End-to-End Analytics Pipeline

> **Dataset:** DataCo Smart Supply Chain for Big Data Analysis (Kaggle, CC BY 4.0)  
> **Period:** January 2015 – December 2017 · 180,519 transactions · 6 global markets  
> **Stack:** Python 3.14 · DuckDB · pandas · statsmodels · Prophet · XGBoost · matplotlib

---

## Key Findings

| Finding | Detail |
|---------|--------|
| **54.8% late delivery rate** | Flat across all 3 years — structural, not operational |
| **First Class = 95% late** | Scheduled window is 1 day; actual is 2 days — an SLA calibration error |
| **−33.4% average profit margin** | The business operates at a consistent net loss |
| **Revenue declining, orders growing** | Monthly revenue fell 52% while order count rose 19% |
| **Best forecast: XGBoost** | RMSE $374K vs ARIMA $427K vs Prophet $431K (3-month test) |

---

## Charts

<table>
<tr>
<td><img src="outputs/charts/late_by_shipping_mode.png" width="420"/><br><sub>Late rate by shipping mode</sub></td>
<td><img src="outputs/charts/revenue_trend_annotated.png" width="420"/><br><sub>Revenue trend + STL + late rate</sub></td>
</tr>
<tr>
<td><img src="outputs/charts/top_categories_revenue.png" width="420"/><br><sub>Top 10 categories by revenue</sub></td>
<td><img src="outputs/charts/region_late_heatmap.png" width="420"/><br><sub>Late delivery by market & region</sub></td>
</tr>
<tr>
<td><img src="outputs/charts/shipping_variance_dist.png" width="420"/><br><sub>Shipping variance distribution (violin)</sub></td>
<td><img src="outputs/charts/forecast_final.png" width="420"/><br><sub>ARIMA vs Prophet vs XGBoost forecast</sub></td>
</tr>
</table>

---

## Project Structure

```
dataco-supply-chain/
├── data/
│   ├── raw/                        # Raw CSVs (gitignored — download from Kaggle)
│   ├── processed/                  # Analysis output CSVs (q1–q6, forecasts)
│   ├── sql/                        # DuckDB database (gitignored — run db_setup.py)
│   └── tableau/                    # Tableau-ready flat CSVs
├── docs/
│   ├── schema_registry.md          # Full column audit (53 columns)
│   ├── cleaning_decisions.md       # Documented cleaning rationale
│   ├── sql_layer.md                # DuckDB view documentation
│   ├── findings.md                 # Accumulated phase-by-phase observations
│   └── final_report.md             # ⭐ Consolidated analysis report
├── notebooks/
│   ├── 01_schema.ipynb
│   └── 04_forecasting.ipynb
├── outputs/
│   └── charts/                     # 10 publication-quality PNG charts
├── sql/
│   ├── 01_views.sql                # DuckDB view definitions
│   └── 02_analysis_queries.sql     # 6 analysis queries
└── src/
    ├── schema_profiling.py         # Prompt 1 — schema audit
    ├── cleaning.py                 # Prompt 2 — data cleaning
    ├── db_setup.py                 # Prompt 3 — DuckDB + 4 views
    ├── analysis_queries.py         # Prompt 4 — 6 SQL queries
    ├── timeseries.py               # Prompt 5 — STL decomposition, ACF/PACF
    ├── forecasting.py              # Prompt 6 — ARIMA / Prophet / XGBoost
    ├── tableau_export.py           # Prompt 7 — 5 Tableau CSVs
    ├── charts.py                   # Prompt 8 — 6 publication charts
    └── consolidate.py              # Prompt 9 — final_report.md
```

---

## Reproducing the Pipeline

### 1 · Prerequisites

```bash
# Python 3.12+ required
git clone https://github.com/rizzshi/dataco-supply-chain.git
cd dataco-supply-chain
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2 · Download the dataset

Download from [Kaggle — DataCo Smart Supply Chain](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) and place both files in `data/raw/`:

```
data/raw/DataCoSupplyChainDataset.csv
data/raw/DescriptionDataCoSupplyChain.csv
```

### 3 · Run the pipeline (in order)

```bash
python src/schema_profiling.py    # Step 1 — schema audit
python src/cleaning.py            # Step 2 — clean data
python src/db_setup.py            # Step 3 — build DuckDB
python src/analysis_queries.py    # Step 4 — SQL analysis
python src/timeseries.py          # Step 5 — time series
python src/forecasting.py         # Step 6 — forecasting
python src/tableau_export.py      # Step 7 — Tableau exports
python src/charts.py              # Step 8 — charts
python src/consolidate.py         # Step 9 — final report
```

---

## Methodology

### Data Cleaning
- Dropped 5 columns: `Product Description` (100% null), `Order Zipcode` (86% null), and 3 zero-variance columns
- Added `Customer Lname_null_flag` for 8 rows with missing surnames
- 0 duplicate rows detected
- 2018 data retained in cleaned CSV but excluded from time-series / forecasting (only 1 month)

### SQL Layer (DuckDB)
Four analytical views built on the cleaned CSV:

| View | Rows | Purpose |
|------|------|---------|
| `v_orders` | 65,752 | Order-level (one row per order) |
| `v_order_items` | 180,519 | Item-level detail |
| `v_customers` | 20,652 | Customer dimension |
| `v_delivery_performance` | 180,519 | Computed: `shipping_variance`, `is_late`, `order_yearmonth` |

### Forecasting
- **Train:** 2015-01 → 2017-09 (33 months)
- **Test:** 2017-10 → 2017-12 (3 months)  
- **ARIMA:** auto_arima → ARIMA(2,1,0), AIC = 756.8
- **Prophet:** additive yearly seasonality
- **XGBoost:** lag-1 through lag-6 + 3-month rolling mean + month-of-year

| Model | RMSE | MAE | MAPE |
|-------|------|-----|------|
| **XGBoost** | **$374,630** | **$323,256** | **62.8%** |
| ARIMA(2,1,0) | $427,585 | $365,400 | 71.7% |
| Prophet | $431,861 | $369,426 | 72.5% |

---

## Recommendations

1. **Recalibrate First Class SLA** — scheduled 1 day → actual 2 days. Fix the schedule, not the logistics.
2. **Investigate revenue-per-order decline** — orders +19%, revenue −52% over 3 years.
3. **Address structural negative margins** — −33.4% average across all years.
4. **Deploy XGBoost for operational forecasting** — retrain monthly, use for inventory pre-positioning.
5. **Monitor Standard Class as benchmark** — only mode with near-zero average variance.

---

## Tableau Dashboards

Five flat CSVs in `data/tableau/` for Tableau connection:

| File | Rows | Use |
|------|------|-----|
| `tableau_orders_flat.csv` | 639,309 | Primary fact table (gitignored — regenerate via `tableau_export.py`) |
| `tableau_monthly_kpis.csv` | 37 | Time-series line charts |
| `tableau_delivery_heatmap.csv` | 199 | Shipping mode × category heatmap |
| `tableau_category_trends.csv` | 853 | Multi-line category chart |
| `tableau_forecast.csv` | 36 | Actual + forecast overlay |

---

## Licence

Dataset: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — Constante, Fabian, et al.  
Code: MIT
