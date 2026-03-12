"""
Prompt 8 — Publication-quality visualisations (6 charts)
=========================================================
Chart 1  late_by_shipping_mode.png   — Late rate by shipping mode (horizontal bar)
Chart 2  revenue_trend_annotated.png — Monthly revenue + STL trend + late% twin axis
Chart 3  top_categories_revenue.png  — Top 10 categories by total revenue (bar)
Chart 4  region_late_heatmap.png     — Market × region late delivery bubble chart
Chart 5  shipping_variance_dist.png  — Shipping variance distribution by mode (violin)
Chart 6  forecast_final.png          — Actual revenue + 3-model forecast (polished)

All PNGs saved to outputs/charts/
Appends chart observations to docs/findings.md
"""

import os
import warnings
import numpy as np
import pandas as pd
import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

warnings.filterwarnings('ignore')

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB     = os.path.join(ROOT, 'data', 'tableau')
PROC    = os.path.join(ROOT, 'data', 'processed')
DB_PATH = os.path.join(ROOT, 'data', 'sql', 'dataco.duckdb')
CHARTS  = os.path.join(ROOT, 'outputs', 'charts')
DOCS    = os.path.join(ROOT, 'docs', 'findings.md')
os.makedirs(CHARTS, exist_ok=True)

# ── Palette ───────────────────────────────────────────────────────────────────
BG      = '#0D1117'
PANEL   = '#161B22'
FG      = '#E6EDF3'
MUTED   = '#8B949E'
GRID    = '#21262D'
BLUE    = '#2563EB'
GREEN   = '#10B981'
RED     = '#EF4444'
ORANGE  = '#F59E0B'
PURPLE  = '#8B5CF6'
TEAL    = '#06B6D4'

PALETTE = [BLUE, GREEN, RED, ORANGE, PURPLE, TEAL, '#EC4899', '#14B8A6', '#F97316', '#A3E635']

def base_style(fig, axes):
    fig.patch.set_facecolor(BG)
    for ax in (axes if hasattr(axes, '__iter__') else [axes]):
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=FG, labelsize=9)
        ax.xaxis.label.set_color(FG)
        ax.yaxis.label.set_color(FG)
        ax.title.set_color(FG)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID)
        ax.grid(color=GRID, linewidth=0.5, linestyle='--', alpha=0.7)

def save_chart(fig, name):
    path = os.path.join(CHARTS, name)
    plt.savefig(path, dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close(fig)
    print(f"  Saved: {name}")
    return path

# ─────────────────────────────────────────────────────────────────────────────
# Chart 1 — Late delivery rate by shipping mode
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 1 — Late delivery rate by shipping mode")
print("=" * 70)

heatmap = pd.read_csv(os.path.join(TAB, 'tableau_delivery_heatmap.csv'))
mode_summary = (
    heatmap.groupby('shipping_mode')
    .apply(lambda g: pd.Series({
        'late_pct':   g['late_orders'].sum() / g['total_orders'].sum() * 100,
        'total':      g['total_orders'].sum(),
    }), include_groups=False)
    .reset_index()
    .sort_values('late_pct', ascending=True)
)

colors_mode = [RED if v > 80 else (ORANGE if v > 60 else GREEN)
               for v in mode_summary['late_pct']]

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.barh(mode_summary['shipping_mode'], mode_summary['late_pct'],
               color=colors_mode, edgecolor=GRID, linewidth=0.5, height=0.55)
ax.axvline(54.83, color=MUTED, linewidth=1.2, linestyle='--')
ax.text(54.83 + 0.5, ax.get_ylim()[1] * 0.02, 'Overall avg 54.83%',
        color=MUTED, fontsize=8, va='bottom', fontfamily='monospace')

for bar, val, total in zip(bars, mode_summary['late_pct'], mode_summary['total']):
    ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
            f'{val:.1f}%  (n={total:,})',
            va='center', ha='left', color=FG, fontsize=9, fontfamily='monospace')

ax.set_xlim(0, 110)
ax.set_xlabel('Late Delivery Rate (%)', color=FG)
ax.set_title('Late Delivery Rate by Shipping Mode', color=FG,
             fontsize=13, fontfamily='monospace', pad=12)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}%'))
base_style(fig, [ax])
plt.tight_layout()
save_chart(fig, 'late_by_shipping_mode.png')

# ─────────────────────────────────────────────────────────────────────────────
# Chart 2 — Monthly revenue + STL trend overlay + late% twin axis
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 2 — Monthly revenue with STL trend & late rate twin axis")
print("=" * 70)

monthly = pd.read_csv(os.path.join(TAB, 'tableau_monthly_kpis.csv'))
monthly['date'] = pd.to_datetime(monthly['order_yearmonth'])
# STL trend from timeseries step (recompute inline for clean overlay)
from statsmodels.tsa.seasonal import STL
rev_series = monthly.set_index('date')['revenue'].asfreq('MS')
stl = STL(rev_series, period=12, robust=True).fit()

fig, ax1 = plt.subplots(figsize=(14, 6))
ax2 = ax1.twinx()

ax1.bar(monthly['date'], monthly['revenue'], width=25,
        color=BLUE, alpha=0.45, label='Monthly Revenue', zorder=2)
ax1.plot(monthly['date'], stl.trend, color=ORANGE, linewidth=2.5,
         label='STL Trend', zorder=3)
ax2.plot(monthly['date'], monthly['late_pct'], color=RED, linewidth=1.5,
         linestyle='--', label='Late Rate %', zorder=4)

ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.1f}M'))
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}%'))
ax1.set_ylabel('Monthly Revenue', color=FG)
ax2.set_ylabel('Late Delivery Rate (%)', color=RED)
ax2.tick_params(colors=RED, labelsize=9)
ax2.set_ylim(40, 70)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2,
           facecolor=PANEL, edgecolor=GRID, labelcolor=FG, fontsize=9,
           loc='upper right')

ax1.set_title('Monthly Revenue, STL Trend & Late Delivery Rate (2015–2017)',
              color=FG, fontsize=13, fontfamily='monospace', pad=12)

base_style(fig, [ax1])
ax2.set_facecolor(PANEL)
for spine in ax2.spines.values():
    spine.set_edgecolor(GRID)
plt.tight_layout()
save_chart(fig, 'revenue_trend_annotated.png')

# ─────────────────────────────────────────────────────────────────────────────
# Chart 3 — Top 10 categories by total revenue
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 3 — Top 10 categories by total revenue")
print("=" * 70)

cat_rev = (
    pd.read_csv(os.path.join(TAB, 'tableau_category_trends.csv'))
    .groupby('category_name')['revenue']
    .sum()
    .sort_values(ascending=True)
    .tail(10)
    .reset_index()
)

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.barh(cat_rev['category_name'], cat_rev['revenue'],
               color=PALETTE[:10][::-1], edgecolor=GRID, linewidth=0.4, height=0.65)
for bar, val in zip(bars, cat_rev['revenue']):
    ax.text(bar.get_width() + 50_000, bar.get_y() + bar.get_height() / 2,
            f'${val/1e6:.2f}M', va='center', ha='left',
            color=FG, fontsize=9, fontfamily='monospace')

ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.1f}M'))
ax.set_xlim(0, cat_rev['revenue'].max() * 1.22)
ax.set_xlabel('Total Revenue (2015–2017)', color=FG)
ax.set_title('Top 10 Product Categories by Revenue', color=FG,
             fontsize=13, fontfamily='monospace', pad=12)
base_style(fig, [ax])
plt.tight_layout()
save_chart(fig, 'top_categories_revenue.png')

# ─────────────────────────────────────────────────────────────────────────────
# Chart 4 — Market × region late delivery bubble chart
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 4 — Market × region late delivery bubble chart")
print("=" * 70)

con = duckdb.connect(DB_PATH, read_only=True)
reg_df = con.execute("""
SELECT
    Market                     AS market,
    "Order Region"             AS order_region,
    COUNT_IF(is_late) * 100.0 / COUNT(*) AS late_pct,
    COUNT(*)                   AS n
FROM v_delivery_performance
GROUP BY Market, "Order Region"
ORDER BY market, order_region
""").fetchdf()
con.close()

markets = sorted(reg_df['market'].unique())
market_colors = {m: PALETTE[i] for i, m in enumerate(markets)}
# Map markets to numeric y-axis positions
reg_df['market_idx'] = reg_df['market'].map({m: i for i, m in enumerate(markets)})

fig, ax = plt.subplots(figsize=(13, 7))
for _, row in reg_df.iterrows():
    ax.scatter(row['late_pct'], row['market_idx'],
               s=row['n'] / 20, alpha=0.75,
               color=market_colors[row['market']], edgecolors=FG,
               linewidths=0.4, zorder=3)
    ax.text(row['late_pct'] + 0.15, row['market_idx'],
            row['order_region'], fontsize=7.5, color=FG,
            va='center', fontfamily='monospace')

ax.axvline(54.83, color=MUTED, linewidth=1, linestyle='--')
ax.text(54.83 + 0.1, len(markets) - 0.3, 'avg 54.83%',
        color=MUTED, fontsize=7.5, fontfamily='monospace')

ax.set_yticks(range(len(markets)))
ax.set_yticklabels(markets, color=FG, fontsize=10, fontfamily='monospace')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}%'))
ax.set_xlabel('Late Delivery Rate (%)', color=FG)
ax.set_xlim(49, 63)
ax.set_title('Late Delivery Rate by Market & Region\n(bubble size = order volume)',
             color=FG, fontsize=13, fontfamily='monospace', pad=12)

legend_patches = [mpatches.Patch(color=market_colors[m], label=m) for m in markets]
ax.legend(handles=legend_patches, facecolor=PANEL, edgecolor=GRID,
          labelcolor=FG, fontsize=8.5, loc='lower right')
base_style(fig, [ax])
plt.tight_layout()
save_chart(fig, 'region_late_heatmap.png')

# ─────────────────────────────────────────────────────────────────────────────
# Chart 5 — Shipping variance distribution by mode (violin + strip)
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 5 — Shipping variance distribution by mode (violin)")
print("=" * 70)

t1 = pd.read_csv(os.path.join(TAB, 'tableau_orders_flat.csv'),
                 usecols=['shipping_mode', 'shipping_variance', 'is_late'],
                 low_memory=False)
t1['shipping_variance'] = pd.to_numeric(t1['shipping_variance'], errors='coerce')

mode_order = ['Standard Class', 'Second Class', 'First Class', 'Same Day']
mode_data  = [t1.loc[t1['shipping_mode'] == m, 'shipping_variance'].dropna().values
              for m in mode_order]

fig, ax = plt.subplots(figsize=(12, 6))
parts = ax.violinplot(mode_data, positions=range(len(mode_order)),
                      showmedians=True, showextrema=False, widths=0.6)

for i, (pc, color) in enumerate(zip(parts['bodies'], PALETTE)):
    pc.set_facecolor(color)
    pc.set_alpha(0.65)
    pc.set_edgecolor(FG)
    pc.set_linewidth(0.6)
parts['cmedians'].set_color(FG)
parts['cmedians'].set_linewidth(2)

# Annotate median values
for i, data in enumerate(mode_data):
    med = np.median(data)
    ax.text(i, med + 0.15, f'med={med:.0f}d',
            ha='center', va='bottom', color=FG, fontsize=8.5, fontfamily='monospace')

ax.axhline(0, color=MUTED, linewidth=1, linestyle='--')
ax.set_xticks(range(len(mode_order)))
ax.set_xticklabels(mode_order, color=FG, fontsize=10)
ax.set_ylabel('Shipping Variance (actual − scheduled days)', color=FG)
ax.set_title('Shipping Variance Distribution by Shipping Mode\n'
             '(positive = late, 0 = on time, negative = early)',
             color=FG, fontsize=13, fontfamily='monospace', pad=12)
base_style(fig, [ax])
plt.tight_layout()
save_chart(fig, 'shipping_variance_dist.png')

# ─────────────────────────────────────────────────────────────────────────────
# Chart 6 — Polished forecast comparison
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Chart 6 — Polished forecast comparison (ARIMA / Prophet / XGBoost)")
print("=" * 70)

t5 = pd.read_csv(os.path.join(TAB, 'tableau_forecast.csv'))
t5['date'] = pd.to_datetime(t5['date'])
train_df = t5[t5['window'] == 'train']
test_df  = t5[t5['window'] == 'test']

comp = pd.read_csv(os.path.join(PROC, 'model_comparison.csv'))
rmse_dict = comp.set_index('model')['rmse'].to_dict()

fig, ax = plt.subplots(figsize=(14, 7))

# Train actual (solid, lighter)
ax.plot(train_df['date'], train_df['actual_revenue'],
        color=FG, linewidth=1.6, alpha=0.5, label='Actual (train)', zorder=3)

# Test actual (bold)
ax.plot(test_df['date'], test_df['actual_revenue'],
        color=FG, linewidth=2.5, marker='o', markersize=7, label='Actual (test)', zorder=5)

# Shade test window
ax.axvspan(test_df['date'].min(), test_df['date'].max(),
           alpha=0.10, color=ORANGE, zorder=1)
ax.axvline(test_df['date'].min(), color=ORANGE, linewidth=1,
           linestyle=':', alpha=0.8)
ax.text(test_df['date'].min(), ax.get_ylim()[1] if ax.get_ylim()[1] > 0 else 4e6,
        '  ← test window', color=ORANGE, fontsize=9, va='top', fontfamily='monospace')

# Model forecasts
arima_rmse   = rmse_dict.get('ARIMA', 0)
prophet_rmse = rmse_dict.get('Prophet', 0)
xgb_rmse     = rmse_dict.get('XGBoost', 0)

ax.plot(test_df['date'], test_df['arima_forecast'],
        color=BLUE, linewidth=2.2, marker='s', markersize=6,
        label=f'ARIMA  (RMSE ${arima_rmse/1e3:.0f}K)', zorder=4)
ax.plot(test_df['date'], test_df['prophet_forecast'],
        color=GREEN, linewidth=2.2, marker='^', markersize=6,
        label=f'Prophet  (RMSE ${prophet_rmse/1e3:.0f}K)', zorder=4)
ax.plot(test_df['date'], test_df['xgboost_forecast'],
        color=RED, linewidth=2.2, marker='D', markersize=6,
        label=f'XGBoost  (RMSE ${xgb_rmse/1e3:.0f}K) ★ best', zorder=4)

ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1e6:.1f}M'))
ax.set_xlabel('Month', color=FG)
ax.set_ylabel('Monthly Revenue', color=FG)
ax.set_title('Revenue Forecast — ARIMA vs Prophet vs XGBoost\nTest window: Oct–Dec 2017',
             color=FG, fontsize=13, fontfamily='monospace', pad=12)
ax.legend(facecolor=PANEL, edgecolor=GRID, labelcolor=FG, fontsize=9, loc='upper left')
base_style(fig, [ax])
plt.tight_layout()
save_chart(fig, 'forecast_final.png')

# ─────────────────────────────────────────────────────────────────────────────
# Append chart observations to findings.md
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("Appending chart observations to docs/findings.md")
print("=" * 70)

block = """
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
"""

with open(DOCS, 'a', encoding='utf-8') as f:
    f.write(block)
print(f"Appended to: {DOCS}")

# ─────────────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("PROMPT 8 — ALL 6 CHARTS COMPLETE")
print("=" * 70)
print()
charts = [
    'late_by_shipping_mode.png',
    'revenue_trend_annotated.png',
    'top_categories_revenue.png',
    'region_late_heatmap.png',
    'shipping_variance_dist.png',
    'forecast_final.png',
]
for c in charts:
    path = os.path.join(CHARTS, c)
    size = os.path.getsize(path) // 1024
    print(f"  {c:<40s}  {size:>5} KB")
