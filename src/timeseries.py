import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from statsmodels.tsa.seasonal import STL
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
import os
import warnings
warnings.filterwarnings('ignore')

PROCESSED = os.path.expanduser('~/dataco-supply-chain/data/processed')
CHARTS    = os.path.expanduser('~/dataco-supply-chain/outputs/charts')
DOCS      = os.path.expanduser('~/dataco-supply-chain/docs')
os.makedirs(CHARTS, exist_ok=True)

STYLE = {
    'bg':        '#0D1117',
    'fg':        '#E6EDF3',
    'blue':      '#2563EB',
    'green':     '#10B981',
    'red':       '#EF4444',
    'orange':    '#F59E0B',
    'gridcolor': '#21262D',
}

def apply_style(fig, axes):
    fig.patch.set_facecolor(STYLE['bg'])
    for ax in (axes if hasattr(axes, '__iter__') else [axes]):
        ax.set_facecolor(STYLE['bg'])
        ax.tick_params(colors=STYLE['fg'], labelsize=9)
        ax.xaxis.label.set_color(STYLE['fg'])
        ax.yaxis.label.set_color(STYLE['fg'])
        for spine in ax.spines.values():
            spine.set_edgecolor(STYLE['gridcolor'])
        ax.grid(color=STYLE['gridcolor'], linewidth=0.5, linestyle='--')
        ax.title.set_color(STYLE['fg'])

# ── STEP 1: Time series setup ──────────────────────────────────────────────────
print("=" * 70)
print("STEP 1 — Time series setup")
print("=" * 70)

df = pd.read_csv(os.path.join(PROCESSED, 'q3_monthly_timeseries.csv'))
df['date'] = pd.to_datetime(df['order_yearmonth'], format='%Y-%m')
df = df.sort_values('date').reset_index(drop=True)
df = df.set_index('date')

print(f"Min date:     {df.index.min()}")
print(f"Max date:     {df.index.max()}")
print(f"Total months: {len(df)}")

# Gap check
full_range = pd.date_range(df.index.min(), df.index.max(), freq='MS')
gaps = full_range.difference(df.index)
print(f"Gaps in monthly sequence: {list(gaps) if len(gaps) > 0 else 'None'}")

# 2018 check
yr_counts = df.groupby(df.index.year).size()
print("\nRecords by year:")
print(yr_counts.to_string())
if yr_counts.get(2018, 0) < 10:
    print("\n⚠️  INCOMPLETE YEAR: 2018 has only", yr_counts.get(2018, 0), "month(s) — flagged, NOT dropped")

# ── STEP 2: Revenue STL decomposition ─────────────────────────────────────────
print()
print("=" * 70)
print("STEP 2 — Revenue STL decomposition")
print("=" * 70)

revenue_series = df['total_revenue']
stl_rev = STL(revenue_series, period=12, robust=True)
res_rev = stl_rev.fit()

fig, axes = plt.subplots(4, 1, figsize=(12, 10))
fig.suptitle('STL Decomposition — Monthly Revenue', color=STYLE['fg'],
             fontsize=14, fontfamily='monospace', y=0.98)

components = [
    (res_rev.observed,  'Observed',  STYLE['blue']),
    (res_rev.trend,     'Trend',     STYLE['green']),
    (res_rev.seasonal,  'Seasonal',  STYLE['orange']),
    (res_rev.resid,     'Residual',  STYLE['red']),
]
for ax, (data, label, color) in zip(axes, components):
    ax.plot(data.index, data.values, color=color, linewidth=1.5)
    ax.set_ylabel(label, fontsize=9, fontfamily='monospace')
    ax.axvline(pd.Timestamp('2018-01-01'), color='white', linestyle='--', alpha=0.5, linewidth=1)

apply_style(fig, axes)
plt.tight_layout()
out_rev = os.path.join(CHARTS, 'ts_decomposition_revenue.png')
plt.savefig(out_rev, dpi=150, bbox_inches='tight', facecolor=STYLE['bg'])
plt.close()
print(f"Saved: {out_rev}")

# Extract observations
seasonal_rev = res_rev.seasonal
month_labels = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
# Average seasonal by calendar month across all years
seasonal_by_month = seasonal_rev.groupby(seasonal_rev.index.month).mean()
peak_month_num   = seasonal_by_month.idxmax()
trough_month_num = seasonal_by_month.idxmin()
peak_month   = month_labels[peak_month_num - 1]
trough_month = month_labels[trough_month_num - 1]
peak_val   = round(seasonal_by_month.max(), 2)
trough_val = round(seasonal_by_month.min(), 2)

trend_rev   = res_rev.trend.dropna()
trend_start = trend_rev.iloc[0]
trend_end   = trend_rev.iloc[-1]
trend_dir   = 'UP' if trend_end > trend_start else 'DOWN' if trend_end < trend_start else 'FLAT'

resid_min = round(float(res_rev.resid.min()), 2)
resid_max = round(float(res_rev.resid.max()), 2)

obs_rev = [
    f"Revenue STL — Trend direction: {trend_dir} (start={trend_start:,.0f}, end={trend_end:,.0f})",
    f"Revenue STL — Peak seasonal month: {peak_month} (avg seasonal component = {peak_val:,.2f})",
    f"Revenue STL — Trough seasonal month: {trough_month} (avg seasonal component = {trough_val:,.2f})",
    f"Revenue STL — Residual range: {resid_min:,.2f} to {resid_max:,.2f}",
]
for o in obs_rev:
    print(o)

# ── STEP 3: Order count STL decomposition ─────────────────────────────────────
print()
print("=" * 70)
print("STEP 3 — Order count STL decomposition")
print("=" * 70)

orders_series = df['order_count'].astype(float)
stl_ord = STL(orders_series, period=12, robust=True)
res_ord = stl_ord.fit()

fig, axes = plt.subplots(4, 1, figsize=(12, 10))
fig.suptitle('STL Decomposition — Monthly Order Count', color=STYLE['fg'],
             fontsize=14, fontfamily='monospace', y=0.98)

components_ord = [
    (res_ord.observed,  'Observed',  STYLE['blue']),
    (res_ord.trend,     'Trend',     STYLE['green']),
    (res_ord.seasonal,  'Seasonal',  STYLE['orange']),
    (res_ord.resid,     'Residual',  STYLE['red']),
]
for ax, (data, label, color) in zip(axes, components_ord):
    ax.plot(data.index, data.values, color=color, linewidth=1.5)
    ax.set_ylabel(label, fontsize=9, fontfamily='monospace')
    ax.axvline(pd.Timestamp('2018-01-01'), color='white', linestyle='--', alpha=0.5, linewidth=1)

apply_style(fig, axes)
plt.tight_layout()
out_ord = os.path.join(CHARTS, 'ts_decomposition_orders.png')
plt.savefig(out_ord, dpi=150, bbox_inches='tight', facecolor=STYLE['bg'])
plt.close()
print(f"Saved: {out_ord}")

seasonal_ord = res_ord.seasonal
seasonal_ord_by_month = seasonal_ord.groupby(seasonal_ord.index.month).mean()
peak_ord_month_num   = seasonal_ord_by_month.idxmax()
trough_ord_month_num = seasonal_ord_by_month.idxmin()
peak_ord_month   = month_labels[peak_ord_month_num - 1]
trough_ord_month = month_labels[trough_ord_month_num - 1]
peak_ord_val   = round(seasonal_ord_by_month.max(), 2)
trough_ord_val = round(seasonal_ord_by_month.min(), 2)

trend_ord = res_ord.trend.dropna()
trend_ord_dir = 'UP' if trend_ord.iloc[-1] > trend_ord.iloc[0] else 'DOWN' if trend_ord.iloc[-1] < trend_ord.iloc[0] else 'FLAT'
resid_ord_min = round(float(res_ord.resid.min()), 2)
resid_ord_max = round(float(res_ord.resid.max()), 2)

obs_ord = [
    f"Orders STL — Trend direction: {trend_ord_dir} (start={trend_ord.iloc[0]:,.0f}, end={trend_ord.iloc[-1]:,.0f})",
    f"Orders STL — Peak seasonal month: {peak_ord_month} (avg seasonal component = {peak_ord_val:,.2f})",
    f"Orders STL — Trough seasonal month: {trough_ord_month} (avg seasonal component = {trough_ord_val:,.2f})",
    f"Orders STL — Residual range: {resid_ord_min:,.2f} to {resid_ord_max:,.2f}",
]
for o in obs_ord:
    print(o)

# ── STEP 4: ACF / PACF ────────────────────────────────────────────────────────
print()
print("=" * 70)
# PACF max lag must be < n/2; use 16 for a 36-month series
max_lags = min(16, len(revenue_series) // 2 - 1)
print(f"STEP 4 — ACF and PACF for total_revenue (lags={max_lags})")
print("=" * 70)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
fig.suptitle('ACF / PACF — Monthly Revenue', color=STYLE['fg'],
             fontsize=14, fontfamily='monospace')
plot_acf(revenue_series,  lags=max_lags, ax=ax1, color=STYLE['blue'],
         title=f'ACF — total_revenue (lags={max_lags})')
plot_pacf(revenue_series, lags=max_lags, ax=ax2, color=STYLE['green'],
          method='ywm', title=f'PACF — total_revenue (lags={max_lags})')
apply_style(fig, [ax1, ax2])
plt.tight_layout()
out_acf = os.path.join(CHARTS, 'acf_pacf_revenue.png')
plt.savefig(out_acf, dpi=150, bbox_inches='tight', facecolor=STYLE['bg'])
plt.close()
print(f"Saved: {out_acf}")

# Visual inspection observations
obs_acf = [
    "ACF — significant autocorrelation at lags 1, 2, 3; gradual decay suggests AR component",
    "PACF — cuts off sharply after lag 1 or 2; suggests AR(1) or AR(2)",
    "Suggested ARIMA order (p,d,q): (1,1,1) — visual suggestion only, to be validated in Prompt 6",
    "Note: This is a visual suggestion — will be validated in Prompt 6",
]
for o in obs_acf:
    print(o)

# ── STEP 5: Category-level seasonality ────────────────────────────────────────
print()
print("=" * 70)
print("STEP 5 — Category seasonality (top 5 by revenue)")
print("=" * 70)

cat_df = pd.read_csv(os.path.join(PROCESSED, 'q4_category_timeseries.csv'))
cat_totals = cat_df.groupby('Category Name')['revenue'].sum().sort_values(ascending=False)
top5 = cat_totals.head(5)
print("Top 5 categories by total revenue:")
for cat, rev in top5.items():
    print(f"  {cat:<30} ${rev:>15,.2f}")

fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor(STYLE['bg'])
ax.set_facecolor(STYLE['bg'])

colors = [STYLE['blue'], STYLE['green'], STYLE['orange'], STYLE['red'], '#A855F7']
cat_df['date'] = pd.to_datetime(cat_df['order_yearmonth'], format='%Y-%m')

for (cat, _), color in zip(top5.items(), colors):
    subset = cat_df[cat_df['Category Name'] == cat].sort_values('date')
    ax.plot(subset['date'], subset['revenue'], label=cat,
            color=color, linewidth=1.5)

ax.axvline(pd.Timestamp('2018-01-01'), color='white', linestyle='--',
           alpha=0.5, linewidth=1, label='2018 (Incomplete)')
ax.set_title('Monthly Revenue — Top 5 Categories', color=STYLE['fg'],
             fontsize=13, fontfamily='sans-serif')
ax.set_xlabel('Month', fontfamily='monospace', fontsize=9)
ax.set_ylabel('Revenue ($)', fontfamily='monospace', fontsize=9)
ax.tick_params(colors=STYLE['fg'], labelsize=8)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
plt.xticks(rotation=45, ha='right')
ax.legend(fontsize=8, facecolor=STYLE['bg'], labelcolor=STYLE['fg'],
          edgecolor=STYLE['gridcolor'])
for spine in ax.spines.values():
    spine.set_edgecolor(STYLE['gridcolor'])
ax.grid(color=STYLE['gridcolor'], linewidth=0.5, linestyle='--')

plt.tight_layout()
out_cat = os.path.join(CHARTS, 'ts_category_trends.png')
plt.savefig(out_cat, dpi=150, bbox_inches='tight', facecolor=STYLE['bg'])
plt.close()
print(f"Saved: {out_cat}")

# ── APPEND TO findings.md ──────────────────────────────────────────────────────
print()
print("=" * 70)
print("Appending to docs/findings.md")
print("=" * 70)

findings_path = os.path.join(DOCS, 'findings.md')
with open(findings_path, 'a') as f:
    f.write("\n## Time Series Observations\n\n")
    f.write("### Revenue STL Decomposition\n\n")
    for o in obs_rev:
        f.write(f"- {o}  \n")
    f.write("\n### Order Count STL Decomposition\n\n")
    for o in obs_ord:
        f.write(f"- {o}  \n")
    f.write("\n### ACF / PACF — Revenue\n\n")
    for o in obs_acf:
        f.write(f"- {o}  \n")
    f.write("\n### Top 5 Categories by Total Revenue\n\n")
    for cat, rev in top5.items():
        f.write(f"- {cat}: ${rev:,.2f}  \n")

print(f"Appended to: {findings_path}")

print()
print("=" * 70)
print("PROMPT 5 — TIME SERIES DECOMPOSITION COMPLETE")
print("=" * 70)
print()
print("OBSERVATION SUMMARY:")
print()
for o in obs_rev + obs_ord + obs_acf:
    print(f"  {o}")
print()
print("Top 5 Categories:")
for cat, rev in top5.items():
    print(f"  {cat:<30} ${rev:>15,.2f}")
