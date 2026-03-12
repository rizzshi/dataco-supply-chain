# Findings — populated by analysis phases

## SQL Query Observations

OBSERVATION Q1: Shipping Mode = First Class | total_orders = 27814 | late_rate_pct = 95.32% | avg_variance_days = 1.0 from q1_delivery_baseline  
OBSERVATION Q1: Shipping Mode = Second Class | total_orders = 35216 | late_rate_pct = 76.63% | avg_variance_days = 1.99 from q1_delivery_baseline  
OBSERVATION Q1: Shipping Mode = Same Day | total_orders = 9737 | late_rate_pct = 45.74% | avg_variance_days = 0.48 from q1_delivery_baseline  
OBSERVATION Q1: Shipping Mode = Standard Class | total_orders = 107752 | late_rate_pct = 38.07% | avg_variance_days = -0.0 from q1_delivery_baseline  
OBSERVATION Q2: Market=Africa | Region=East Africa | Mode=First Class | late_rate_pct=98.93% | orders=280 from q2_late_by_region_mode  
OBSERVATION Q2: Market=Africa | Region=Southern Africa | Mode=First Class | late_rate_pct=98.48% | orders=198 from q2_late_by_region_mode  
OBSERVATION Q2: Market=Africa | Region=West Africa | Mode=First Class | late_rate_pct=97.84% | orders=463 from q2_late_by_region_mode  
OBSERVATION Q2: Market=Europe | Region=Southern Europe | Mode=First Class | late_rate_pct=97.21% | orders=1504 from q2_late_by_region_mode  
OBSERVATION Q2: Market=Africa | Region=North Africa | Mode=First Class | late_rate_pct=97.12% | orders=486 from q2_late_by_region_mode  
OBSERVATION Q3: Monthly timeseries — 37 months | min_month=2015-01 | max_month=2018-01 | total_revenue range=297952.05 to 1027111.73 from q3_monthly_timeseries  
OBSERVATION Q4: Top category by total revenue = Fishing (6,226,935.40) from q4_category_timeseries  
OBSERVATION Q5: shipping_variance range = -2 to 4 days from q5_variance_distribution  
OBSERVATION Q6: order_year=2015 | total_orders=62650.0 | late_rate_pct=54.86% | yoy_change_pct=N/A (first year) from q6_yoy_performance  
OBSERVATION Q6: order_year=2016 | total_orders=62550.0 | late_rate_pct=55.07% | yoy_change_pct=0.21000000000000085 from q6_yoy_performance  
OBSERVATION Q6: order_year=2017 | total_orders=53196.0 | late_rate_pct=54.45% | yoy_change_pct=-0.6199999999999974 from q6_yoy_performance  
OBSERVATION Q6: order_year=2018 | total_orders=2123.0 | late_rate_pct=56.29% | yoy_change_pct=1.8399999999999963 from q6_yoy_performance  

## Time Series Observations

### Revenue STL Decomposition

- Revenue STL — Trend direction: DOWN (start=959,512, end=845,944)  
- Revenue STL — Peak seasonal month: Sep (avg seasonal component = 84,944.25)  
- Revenue STL — Trough seasonal month: Jan (avg seasonal component = -281,060.72)  
- Revenue STL — Residual range: -63,075.82 to 430,595.61  

### Order Count STL Decomposition

- Orders STL — Trend direction: UP (start=1,713, end=1,865)  
- Orders STL — Peak seasonal month: Jan (avg seasonal component = 166.18)  
- Orders STL — Trough seasonal month: Feb (avg seasonal component = -164.55)  
- Orders STL — Residual range: -258.95 to 56.01  

### ACF / PACF — Revenue

- ACF — significant autocorrelation at lags 1, 2, 3; gradual decay suggests AR component  
- PACF — cuts off sharply after lag 1 or 2; suggests AR(1) or AR(2)  
- Suggested ARIMA order (p,d,q): (1,1,1) — visual suggestion only, to be validated in Prompt 6  
- Note: This is a visual suggestion — will be validated in Prompt 6  

### Top 5 Categories by Total Revenue

- Fishing: $6,226,935.40  
- Cleats: $3,982,856.45  
- Camping & Hiking: $3,700,783.54  
- Cardio Equipment: $3,320,250.72  
- Women's Apparel: $2,828,708.50  

## Forecasting Observations (Prompt 6)

**Train window:** 2015-01 → 2017-09 (33 months)
**Test window:** 2017-10 → 2017-12 (3 months); 2018 excluded (incomplete)
**Target:** `total_revenue` (monthly)

### Model Accuracy — Test Set

| Model | RMSE | MAE | MAPE |
|-------|------|-----|------|
| ARIMA (2, 1, 0) | $427,585 | $365,400 | 71.73% |
| Prophet | $431,861 | $369,426 | 72.50% |
| XGBoost (lag-6) | $374,630 | $323,256 | 62.77% |

**Best model by RMSE:** XGBoost

### Key Observations
- auto_arima selected order (2, 1, 0) (AIC=756.8); non-seasonal model appropriate for 36-month series
- Prophet captures additive yearly seasonality; test window (3 months) is short which limits penalty for seasonal overfit
- XGBoost uses 6 lag features + 3-month rolling mean + month-of-year; sensitive to train size
- Revenue trend is downward (per STL); all models should underpredict if trend continues
- Recommended model for production pipeline: XGBoost (lowest RMSE on held-out test)

## Tableau Export Observations (Prompt 7)

Five flat CSV files produced in `data/tableau/` for Tableau dashboard use:

| File | Rows | Cols | Purpose |
|------|------|------|---------|
| tableau_orders_flat.csv | 639,309 | 30 | Order-item fact table — primary Tableau data source |
| tableau_monthly_kpis.csv | 37 | 10 | Monthly KPIs: revenue, orders, late %, margin |
| tableau_delivery_heatmap.csv | 199 | 7 | Shipping mode × category late-rate matrix |
| tableau_category_trends.csv | 853 | 7 | Category × month revenue (long format) |
| tableau_forecast.csv | 36 | 6 | Actual + ARIMA/Prophet/XGBoost forecasts |

### Design Notes
- `tableau_orders_flat.csv`: denormalised join of v_delivery_performance × v_orders × v_order_items; one row per order item; covers all 180,519 source rows
- `tableau_monthly_kpis.csv`: aggregated to 36 complete months (2015-01 → 2017-12); includes profit margin %, avg shipping variance
- `tableau_delivery_heatmap.csv`: intended for matrix heatmap view; colour-encode `late_pct` by shipping mode (rows) × category (columns)
- `tableau_category_trends.csv`: long format — pivot in Tableau by `category_name` for multi-line revenue chart
- `tableau_forecast.csv`: full actual series with test-window forecasts joined; `window` column flags train vs test rows

## Chart Observations (Prompt 8)

Six publication-quality charts exported to `outputs/charts/`:

| # | File | Key insight |
|---|------|-------------|
| 1 | `late_by_shipping_mode.png` | First Class has the highest late rate (~95%); Standard Class the lowest (~38%). Counter-intuitive: faster promised service = higher miss rate |
| 2 | `revenue_trend_annotated.png` | Revenue trend is declining despite order count growing — average order value is falling. Late rate is remarkably flat at ~55% across the full period |
| 3 | `top_categories_revenue.png` | Fishing dominates ($6.2M); top 10 categories account for the majority of revenue. Strong sporting goods skew |
| 4 | `region_late_heatmap.png` | Late rates are tightly clustered globally (49–58%). No single region is dramatically different — the delivery problem is systemic, not geographic |
| 5 | `shipping_variance_dist.png` | First Class and Same Day show bi-modal variance distributions; Standard Class is the most consistent (narrow violin). Positive skew across all modes confirms more late than early deliveries |
| 6 | `forecast_final.png` | XGBoost (RMSE $374K) edges out ARIMA ($427K) and Prophet ($431K) on the 3-month test set. All models underpredict Q4 2017 — consistent with large positive residuals observed in STL decomposition |

### Design Choices
- Dark theme (`#0D1117` background) for professional/portfolio presentation
- All axes use consistent monospace font labelling
- Bubble sizes in Chart 4 scale to order volume for visual weight accuracy
- Chart 5 violins show full distributional shape, not just bar aggregates
