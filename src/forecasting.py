"""
Prompt 6 — Forecasting: ARIMA (auto), Prophet, XGBoost
=======================================================
Target series : total_revenue (monthly)
Train window  : 2015-01 through 2017-09  (33 months)
Test window   : 2017-10 through 2017-12  (3 months)
Forecast      : 3-month out-of-sample on test set; RMSE / MAE / MAPE comparison
2018          : excluded (incomplete — 1 month only)

Outputs
-------
  data/processed/forecast_arima.csv
  data/processed/forecast_prophet.csv
  data/processed/forecast_xgboost.csv
  data/processed/model_comparison.csv
  outputs/charts/forecast_comparison.png
  docs/findings.md  (appended)
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from statsmodels.tsa.stattools import adfuller
import pmdarima as pm
from prophet import Prophet
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings('ignore')

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC   = os.path.join(ROOT, 'data', 'processed')
CHARTS = os.path.join(ROOT, 'outputs', 'charts')
DOCS   = os.path.join(ROOT, 'docs', 'findings.md')
os.makedirs(CHARTS, exist_ok=True)

# ── Style ─────────────────────────────────────────────────────────────────────
STYLE = {
    'bg':    '#0D1117',
    'panel': '#161B22',
    'fg':    '#E6EDF3',
    'blue':  '#2563EB',
    'green': '#10B981',
    'red':   '#EF4444',
    'orange':'#F59E0B',
    'grid':  '#21262D',
}

def apply_style(fig, axes):
    fig.patch.set_facecolor(STYLE['bg'])
    for ax in axes:
        ax.set_facecolor(STYLE['panel'])
        ax.tick_params(colors=STYLE['fg'], labelsize=9)
        ax.xaxis.label.set_color(STYLE['fg'])
        ax.yaxis.label.set_color(STYLE['fg'])
        ax.title.set_color(STYLE['fg'])
        for spine in ax.spines.values():
            spine.set_edgecolor(STYLE['grid'])
        ax.grid(color=STYLE['grid'], linewidth=0.6, linestyle='--')
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda x, _: f'${x/1_000:.0f}K'))

# ── STEP 0: helpers ────────────────────────────────────────────────────────────
def mape(actual, predicted):
    actual, predicted = np.array(actual), np.array(predicted)
    mask = actual != 0
    return np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100

def metrics(actual, predicted, label):
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    mae  = mean_absolute_error(actual, predicted)
    mp   = mape(actual, predicted)
    print(f"  {label:15s}  RMSE={rmse:>12,.0f}  MAE={mae:>12,.0f}  MAPE={mp:.2f}%")
    return {'model': label, 'rmse': round(rmse, 2), 'mae': round(mae, 2), 'mape_pct': round(mp, 4)}

# ── STEP 1: load & split ───────────────────────────────────────────────────────
print()
print("=" * 70)
print("STEP 1 — Load data and train/test split")
print("=" * 70)

df = pd.read_csv(os.path.join(PROC, 'q3_monthly_timeseries.csv'))
df['date'] = pd.to_datetime(df['order_yearmonth'])
df = df.sort_values('date').reset_index(drop=True)

# Exclude 2018 (incomplete)
df = df[df['date'].dt.year < 2018].copy()

series = df.set_index('date')['total_revenue'].asfreq('MS')

# Train = up to Sep 2017; Test = Oct–Dec 2017
train = series[series.index < '2017-10']
test  = series[series.index >= '2017-10']

print(f"Full series : {series.index[0].date()} → {series.index[-1].date()} ({len(series)} months)")
print(f"Train       : {train.index[0].date()} → {train.index[-1].date()} ({len(train)} months)")
print(f"Test        : {test.index[0].date()}  → {test.index[-1].date()}  ({len(test)} months)")

# ADF stationarity check on train
adf_stat, adf_p, *_ = adfuller(train.values)
print(f"\nADF on train — stat={adf_stat:.4f}, p={adf_p:.4f}  "
      f"({'stationary' if adf_p < 0.05 else 'non-stationary, will difference'})")

comparisons = []

# ── STEP 2: ARIMA via auto_arima ──────────────────────────────────────────────
print()
print("=" * 70)
print("STEP 2 — ARIMA (auto_arima via pmdarima)")
print("=" * 70)

arima_model = pm.auto_arima(
    train,
    start_p=0, max_p=4,
    start_q=0, max_q=4,
    d=None,           # auto-detect integration order
    seasonal=False,   # 36-month series too short for seasonal ARIMA
    information_criterion='aic',
    stepwise=True,
    suppress_warnings=True,
    error_action='ignore',
)
print(f"Selected order : {arima_model.order}")
print(f"AIC            : {arima_model.aic():.2f}")

arima_forecast = arima_model.predict(n_periods=len(test))
arima_df = pd.DataFrame({
    'date':           test.index.strftime('%Y-%m'),
    'actual':         test.values,
    'arima_forecast': arima_forecast,
})
arima_df.to_csv(os.path.join(PROC, 'forecast_arima.csv'), index=False)
print(f"Saved: data/processed/forecast_arima.csv")
comparisons.append(metrics(test.values, arima_forecast, 'ARIMA'))

# ── STEP 3: Prophet ────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("STEP 3 — Prophet")
print("=" * 70)

prophet_train = pd.DataFrame({
    'ds': train.index,
    'y':  train.values,
})
prophet_model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False,
    seasonality_mode='additive',
)
prophet_model.fit(prophet_train)

future = prophet_model.make_future_dataframe(periods=len(test), freq='MS')
forecast_full = prophet_model.predict(future)
prophet_forecast = forecast_full.tail(len(test))['yhat'].values

prophet_df = pd.DataFrame({
    'date':             test.index.strftime('%Y-%m'),
    'actual':           test.values,
    'prophet_forecast': prophet_forecast,
})
prophet_df.to_csv(os.path.join(PROC, 'forecast_prophet.csv'), index=False)
print(f"Saved: data/processed/forecast_prophet.csv")
comparisons.append(metrics(test.values, prophet_forecast, 'Prophet'))

# ── STEP 4: XGBoost with lag features ─────────────────────────────────────────
print()
print("=" * 70)
print("STEP 4 — XGBoost (lag features: lags 1–6, rolling mean 3)")
print("=" * 70)

def make_lag_features(s, n_lags=6, roll=3):
    d = pd.DataFrame({'y': s})
    for lag in range(1, n_lags + 1):
        d[f'lag_{lag}'] = d['y'].shift(lag)
    d['roll_mean_3'] = d['y'].shift(1).rolling(roll).mean()
    d['month']       = d.index.month
    return d.dropna()

full_feat = make_lag_features(series)          # use full series for feature creation
train_feat = full_feat[full_feat.index < '2017-10']
test_feat  = full_feat[full_feat.index >= '2017-10']

X_train = train_feat.drop(columns='y')
y_train = train_feat['y']
X_test  = test_feat.drop(columns='y')
y_test  = test_feat['y']

xgb_model = XGBRegressor(
    n_estimators=200,
    max_depth=3,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    verbosity=0,
)
xgb_model.fit(X_train, y_train)
xgb_forecast = xgb_model.predict(X_test)

xgb_df = pd.DataFrame({
    'date':             y_test.index.strftime('%Y-%m'),
    'actual':           y_test.values,
    'xgboost_forecast': xgb_forecast,
})
xgb_df.to_csv(os.path.join(PROC, 'forecast_xgboost.csv'), index=False)
print(f"Saved: data/processed/forecast_xgboost.csv")

# Align actual vs XGB (test_feat may differ from test if lags drop rows)
xgb_actual = y_test.values
comparisons.append(metrics(xgb_actual, xgb_forecast, 'XGBoost'))

# ── STEP 5: Model comparison table ────────────────────────────────────────────
print()
print("=" * 70)
print("STEP 5 — Model comparison")
print("=" * 70)

comp_df = pd.DataFrame(comparisons)
comp_df = comp_df.sort_values('rmse').reset_index(drop=True)
comp_df.to_csv(os.path.join(PROC, 'model_comparison.csv'), index=False)
print(comp_df.to_string(index=False))
print(f"\nSaved: data/processed/model_comparison.csv")
best_model = comp_df.iloc[0]['model']
print(f"\nBest model by RMSE: {best_model}")

# ── STEP 6: Forecast comparison chart ─────────────────────────────────────────
print()
print("=" * 70)
print("STEP 6 — Forecast comparison chart")
print("=" * 70)

fig, ax = plt.subplots(figsize=(14, 6))
fig.suptitle('Monthly Revenue Forecast — ARIMA vs Prophet vs XGBoost',
             color=STYLE['fg'], fontsize=13, fontfamily='monospace')

# Full actual series (train + test)
ax.plot(series.index, series.values, color=STYLE['fg'],
        linewidth=1.5, label='Actual', zorder=3)

# Shade train/test boundary
ax.axvspan(test.index[0], test.index[-1],
           alpha=0.12, color=STYLE['orange'], label='Test window (Oct–Dec 2017)')

# Model forecasts on test period
ax.plot(test.index, arima_forecast,   color=STYLE['blue'],
        linewidth=2, marker='o', markersize=5, label=f'ARIMA {arima_model.order}')
ax.plot(test.index, prophet_forecast, color=STYLE['green'],
        linewidth=2, marker='s', markersize=5, label='Prophet')
ax.plot(test.index, xgb_forecast,    color=STYLE['red'],
        linewidth=2, marker='^', markersize=5, label='XGBoost (lag features)')

ax.set_xlabel('Month', color=STYLE['fg'])
ax.set_ylabel('Total Revenue', color=STYLE['fg'])
ax.legend(facecolor=STYLE['panel'], edgecolor=STYLE['grid'],
          labelcolor=STYLE['fg'], fontsize=9)

apply_style(fig, [ax])
plt.tight_layout()
out_fc = os.path.join(CHARTS, 'forecast_comparison.png')
plt.savefig(out_fc, dpi=150, bbox_inches='tight', facecolor=STYLE['bg'])
plt.close()
print(f"Saved: {out_fc}")

# ── STEP 7: Append to docs/findings.md ─────────────────────────────────────────
print()
print("=" * 70)
print("Appending to docs/findings.md")
print("=" * 70)

arima_rmse   = comp_df.loc[comp_df['model'] == 'ARIMA',   'rmse'].values[0]
prophet_rmse = comp_df.loc[comp_df['model'] == 'Prophet', 'rmse'].values[0]
xgb_rmse     = comp_df.loc[comp_df['model'] == 'XGBoost', 'rmse'].values[0]

arima_mape   = comp_df.loc[comp_df['model'] == 'ARIMA',   'mape_pct'].values[0]
prophet_mape = comp_df.loc[comp_df['model'] == 'Prophet', 'mape_pct'].values[0]
xgb_mape     = comp_df.loc[comp_df['model'] == 'XGBoost', 'mape_pct'].values[0]

block = f"""
## Forecasting Observations (Prompt 6)

**Train window:** 2015-01 → 2017-09 (33 months)
**Test window:** 2017-10 → 2017-12 (3 months); 2018 excluded (incomplete)
**Target:** `total_revenue` (monthly)

### Model Accuracy — Test Set

| Model | RMSE | MAE | MAPE |
|-------|------|-----|------|
| ARIMA {arima_model.order} | ${arima_rmse:,.0f} | ${comp_df.loc[comp_df['model']=='ARIMA','mae'].values[0]:,.0f} | {arima_mape:.2f}% |
| Prophet | ${prophet_rmse:,.0f} | ${comp_df.loc[comp_df['model']=='Prophet','mae'].values[0]:,.0f} | {prophet_mape:.2f}% |
| XGBoost (lag-6) | ${xgb_rmse:,.0f} | ${comp_df.loc[comp_df['model']=='XGBoost','mae'].values[0]:,.0f} | {xgb_mape:.2f}% |

**Best model by RMSE:** {best_model}

### Key Observations
- auto_arima selected order {arima_model.order} (AIC={arima_model.aic():.1f}); non-seasonal model appropriate for 36-month series
- Prophet captures additive yearly seasonality; test window (3 months) is short which limits penalty for seasonal overfit
- XGBoost uses 6 lag features + 3-month rolling mean + month-of-year; sensitive to train size
- Revenue trend is downward (per STL); all models should underpredict if trend continues
- Recommended model for production pipeline: {best_model} (lowest RMSE on held-out test)
"""

with open(DOCS, 'a', encoding='utf-8') as f:
    f.write(block)

print(f"Appended to: {DOCS}")

# ── Done ───────────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("PROMPT 6 — FORECASTING COMPLETE")
print("=" * 70)
print()
print("OUTPUTS:")
print("  data/processed/forecast_arima.csv")
print("  data/processed/forecast_prophet.csv")
print("  data/processed/forecast_xgboost.csv")
print("  data/processed/model_comparison.csv")
print("  outputs/charts/forecast_comparison.png")
print()
print("MODEL COMPARISON:")
print(comp_df.to_string(index=False))
