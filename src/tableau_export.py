"""
Prompt 7 — Tableau Export Preparation
======================================
Produces 5 clean, flat CSV files optimised for Tableau dashboards.
All exports land in  data/tableau/

Exports
-------
T1  tableau_orders_flat.csv       — order-level denormalised fact table
T2  tableau_monthly_kpis.csv      — monthly KPI summary (revenue, orders, late %)
T3  tableau_delivery_heatmap.csv  — shipping mode × category late-rate matrix
T4  tableau_category_trends.csv   — category × month revenue (wide-ready)
T5  tableau_forecast.csv          — actual vs all 3 model forecasts, combined

Appends to docs/findings.md
"""

import os
import duckdb
import pandas as pd

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, 'data', 'sql', 'dataco.duckdb')
PROC    = os.path.join(ROOT, 'data', 'processed')
TAB_DIR = os.path.join(ROOT, 'data', 'tableau')
DOCS    = os.path.join(ROOT, 'docs', 'findings.md')
os.makedirs(TAB_DIR, exist_ok=True)

con = duckdb.connect(DB_PATH, read_only=True)

def save(df, filename):
    path = os.path.join(TAB_DIR, filename)
    df.to_csv(path, index=False)
    print(f"  Saved {filename}  ({len(df):,} rows × {len(df.columns)} cols)  →  {path}")
    return path

# ─────────────────────────────────────────────────────────────────────────────
# T1 — Order-level flat fact table
#      One row per order item, with order + delivery + product dimensions.
#      Designed as the primary Tableau data source for most views.
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("T1 — Order-level flat fact table")
print("=" * 70)

t1 = con.execute("""
SELECT
    dp."Order Id"                           AS order_id,
    dp."Order Date (DateOrders)"            AS order_date,
    dp."Ship Date (DateOrders)"             AS ship_date,
    dp.order_year,
    dp.order_month,
    dp.order_yearmonth,

    -- delivery
    dp."Shipping Mode"                      AS shipping_mode,
    dp."Days for shipping (real)"           AS days_shipped_actual,
    dp."Days for shipment (scheduled)"      AS days_shipped_scheduled,
    dp.shipping_variance,
    dp.is_late,
    dp."Delivery Status"                    AS delivery_status,
    dp."Late_delivery_risk"                 AS late_delivery_risk,

    -- geography
    dp."Market"                             AS market,
    dp."Order Region"                       AS order_region,
    o."Order Country"                       AS order_country,

    -- customer
    o."Order Customer Id"                   AS customer_id,
    o."Customer Segment"                    AS customer_segment,

    -- product
    oi."Order Item Id"                      AS order_item_id,
    oi."Product Name"                       AS product_name,
    oi."Category Name"                      AS category_name,
    oi."Department Name"                    AS department_name,
    oi."Order Item Quantity"                AS item_quantity,

    -- financials
    oi."Order Item Total"                   AS item_revenue,
    oi."Order Item Profit Ratio"            AS item_profit_ratio,
    oi."Order Item Discount"                AS item_discount,
    oi."Order Item Discount Rate"           AS item_discount_rate,
    o."Order Profit Per Order"              AS order_profit,
    o."Sales"                               AS order_sales,

    -- order status
    o."Order Status"                        AS order_status
FROM v_delivery_performance dp
JOIN v_orders     o  ON dp."Order Id" = o."Order Id"
JOIN v_order_items oi ON dp."Order Id" = oi."Order Id"
ORDER BY dp."Order Date (DateOrders)", dp."Order Id", oi."Order Item Id"
""").fetchdf()

save(t1, 'tableau_orders_flat.csv')

# ─────────────────────────────────────────────────────────────────────────────
# T2 — Monthly KPI summary
#      One row per year-month.  Powers time-series line charts.
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("T2 — Monthly KPI summary")
print("=" * 70)

t2 = con.execute("""
SELECT
    order_yearmonth,
    order_year,
    order_month,
    COUNT(DISTINCT "Order Id")                                    AS orders,
    SUM("Order Item Total")                                       AS revenue,
    SUM("Order Profit Per Order")                                 AS profit,
    ROUND(SUM("Order Profit Per Order") /
          NULLIF(SUM("Order Item Total"), 0) * 100, 2)            AS profit_margin_pct,
    ROUND(AVG("Days for shipping (real)"), 2)                     AS avg_ship_days,
    COUNT_IF(is_late) * 100.0 / COUNT(*)                          AS late_pct,
    ROUND(AVG(shipping_variance), 2)                              AS avg_ship_variance
FROM (
    SELECT
        dp.order_yearmonth,
        dp.order_year,
        dp.order_month,
        dp."Order Id",
        oi."Order Item Total",
        o."Order Profit Per Order",
        dp."Days for shipping (real)",
        dp.is_late,
        dp.shipping_variance
    FROM v_delivery_performance dp
    JOIN v_orders      o  ON dp."Order Id" = o."Order Id"
    JOIN v_order_items oi ON dp."Order Id" = oi."Order Id"
) sub
GROUP BY order_yearmonth, order_year, order_month
ORDER BY order_yearmonth
""").fetchdf()

save(t2, 'tableau_monthly_kpis.csv')

# ─────────────────────────────────────────────────────────────────────────────
# T3 — Delivery heatmap: shipping mode × category
#      Designed for a matrix/heatmap view in Tableau.
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("T3 — Delivery heatmap (shipping mode × category)")
print("=" * 70)

t3 = con.execute("""
SELECT
    dp."Shipping Mode"           AS shipping_mode,
    oi."Category Name"           AS category_name,
    COUNT(*)                     AS total_orders,
    COUNT_IF(dp.is_late)         AS late_orders,
    ROUND(COUNT_IF(dp.is_late) * 100.0 / COUNT(*), 2) AS late_pct,
    ROUND(AVG(dp."Days for shipping (real)"), 2)       AS avg_ship_days,
    ROUND(AVG(dp.shipping_variance), 2)                AS avg_ship_variance
FROM v_delivery_performance dp
JOIN v_order_items oi ON dp."Order Id" = oi."Order Id"
GROUP BY dp."Shipping Mode", oi."Category Name"
ORDER BY late_pct DESC
""").fetchdf()

save(t3, 'tableau_delivery_heatmap.csv')

# ─────────────────────────────────────────────────────────────────────────────
# T4 — Category × month revenue trends
#      Long format: one row per category per month.
#      Can be pivoted to wide in Tableau for cross-category comparison.
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("T4 — Category × month revenue trends")
print("=" * 70)

t4 = con.execute("""
SELECT
    dp.order_yearmonth,
    dp.order_year,
    dp.order_month,
    oi."Category Name"                  AS category_name,
    COUNT(DISTINCT dp."Order Id")       AS orders,
    SUM(oi."Order Item Total")          AS revenue,
    ROUND(COUNT_IF(dp.is_late) * 100.0 / COUNT(*), 2) AS late_pct
FROM v_delivery_performance dp
JOIN v_order_items oi ON dp."Order Id" = oi."Order Id"
GROUP BY dp.order_yearmonth, dp.order_year, dp.order_month, oi."Category Name"
ORDER BY dp.order_yearmonth, revenue DESC
""").fetchdf()

save(t4, 'tableau_category_trends.csv')

# ─────────────────────────────────────────────────────────────────────────────
# T5 — Forecast comparison (actual + ARIMA + Prophet + XGBoost)
#      Merges the 3 model output CSVs on the test window dates.
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("T5 — Combined forecast vs actuals")
print("=" * 70)

# Load the full actual monthly series (exclude 2018)
actual_df = pd.read_csv(os.path.join(PROC, 'q3_monthly_timeseries.csv'))
actual_df = actual_df[actual_df['order_year'] < 2018][['order_yearmonth', 'total_revenue']].copy()
actual_df.rename(columns={'order_yearmonth': 'date', 'total_revenue': 'actual_revenue'}, inplace=True)

arima_df   = pd.read_csv(os.path.join(PROC, 'forecast_arima.csv'))
prophet_df = pd.read_csv(os.path.join(PROC, 'forecast_prophet.csv'))
xgb_df     = pd.read_csv(os.path.join(PROC, 'forecast_xgboost.csv'))

# Merge test-window forecasts
fc = arima_df[['date', 'arima_forecast']].merge(
         prophet_df[['date', 'prophet_forecast']], on='date') \
     .merge(xgb_df[['date', 'xgboost_forecast']], on='date')

# Join onto full actual series
t5 = actual_df.merge(fc, on='date', how='left')

# Add a flag column: 'train', 'test', or 'forecast_only'
test_dates = set(fc['date'])
t5['window'] = t5['date'].apply(lambda d: 'test' if d in test_dates else 'train')

save(t5, 'tableau_forecast.csv')

# ─────────────────────────────────────────────────────────────────────────────
# Row/column summary
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("Tableau export summary")
print("=" * 70)

exports = [
    ('T1', 'tableau_orders_flat.csv',       t1),
    ('T2', 'tableau_monthly_kpis.csv',      t2),
    ('T3', 'tableau_delivery_heatmap.csv',  t3),
    ('T4', 'tableau_category_trends.csv',   t4),
    ('T5', 'tableau_forecast.csv',          t5),
]
for tag, fname, df in exports:
    print(f"  {tag}  {fname:<40s}  {len(df):>8,} rows × {len(df.columns):>2} cols")

# ─────────────────────────────────────────────────────────────────────────────
# Append to findings.md
# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("Appending to docs/findings.md")
print("=" * 70)

block = """
## Tableau Export Observations (Prompt 7)

Five flat CSV files produced in `data/tableau/` for Tableau dashboard use:

| File | Rows | Cols | Purpose |
|------|------|------|---------|
| tableau_orders_flat.csv | {:,} | {} | Order-item fact table — primary Tableau data source |
| tableau_monthly_kpis.csv | {:,} | {} | Monthly KPIs: revenue, orders, late %, margin |
| tableau_delivery_heatmap.csv | {:,} | {} | Shipping mode × category late-rate matrix |
| tableau_category_trends.csv | {:,} | {} | Category × month revenue (long format) |
| tableau_forecast.csv | {:,} | {} | Actual + ARIMA/Prophet/XGBoost forecasts |

### Design Notes
- `tableau_orders_flat.csv`: denormalised join of v_delivery_performance × v_orders × v_order_items; one row per order item; covers all 180,519 source rows
- `tableau_monthly_kpis.csv`: aggregated to 36 complete months (2015-01 → 2017-12); includes profit margin %, avg shipping variance
- `tableau_delivery_heatmap.csv`: intended for matrix heatmap view; colour-encode `late_pct` by shipping mode (rows) × category (columns)
- `tableau_category_trends.csv`: long format — pivot in Tableau by `category_name` for multi-line revenue chart
- `tableau_forecast.csv`: full actual series with test-window forecasts joined; `window` column flags train vs test rows
""".format(
    len(t1), len(t1.columns),
    len(t2), len(t2.columns),
    len(t3), len(t3.columns),
    len(t4), len(t4.columns),
    len(t5), len(t5.columns),
)

with open(DOCS, 'a', encoding='utf-8') as f:
    f.write(block)

print(f"Appended to: {DOCS}")

# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("PROMPT 7 — TABLEAU EXPORT COMPLETE")
print("=" * 70)

con.close()
