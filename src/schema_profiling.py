import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

RAW  = os.path.expanduser('~/dataco-supply-chain/data/raw')
DOCS = os.path.expanduser('~/dataco-supply-chain/docs')

# ── LOAD ──────────────────────────────────────────────────────────────────────
print("=" * 70)
print("LOADING DATA")
print("=" * 70)
df = pd.read_csv(os.path.join(RAW, 'DataCoSupplyChainDataset.csv'),
                 encoding='latin-1', low_memory=False)

desc_path = os.path.join(RAW, 'DescriptionDataCoSupplyChain.csv')
if os.path.exists(desc_path):
    desc_df = pd.read_csv(desc_path, encoding='latin-1')
    print("DescriptionDataCoSupplyChain.csv loaded:")
    print(desc_df.to_string())
    print()

# ── STEP 1: BASIC SHAPE ──────────────────────────────────────────────────────
print("=" * 70)
print("STEP 1 — BASIC SHAPE")
print("=" * 70)
print(f"Rows:         {df.shape[0]:,}")
print(f"Columns:      {df.shape[1]}")
print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
print()
print("── dtypes ──")
for col in df.columns:
    print(f"  {col:<50} {str(df[col].dtype)}")
print()
print("── head(3) ──")
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 300)
pd.set_option('display.max_colwidth', 30)
print(df.head(3).to_string())
print()

# ── STEP 2: NULL AUDIT ────────────────────────────────────────────────────────
print("=" * 70)
print("STEP 2 — NULL AUDIT")
print("=" * 70)
n = len(df)
audit_rows = []
for col in df.columns:
    null_count = int(df[col].isnull().sum())
    null_pct   = null_count / n * 100
    nunique    = int(df[col].nunique(dropna=True))
    uniq_ratio = nunique / n
    flag = ""
    if null_pct > 50:
        flag += " HIGH NULL [!]"
    if nunique == 1:
        flag += " ZERO VARIANCE [!]"
    audit_rows.append({
        'column': col,
        'dtype': str(df[col].dtype),
        'null_count': null_count,
        'null_pct': round(null_pct, 2),
        'nunique': nunique,
        'uniqueness_ratio': round(uniq_ratio, 4),
        'flags': flag.strip()
    })

audit = pd.DataFrame(audit_rows).sort_values('null_pct', ascending=False)
for _, r in audit.iterrows():
    print(f"  {r['column']:<50} {r['dtype']:<10} nulls={r['null_count']:>7} ({r['null_pct']:>6.2f}%)  nunique={r['nunique']:>7}  {r['flags']}")
print()

# ── STEP 3: DATE FIELDS ───────────────────────────────────────────────────────
print("=" * 70)
print("STEP 3 — DATE FIELDS")
print("=" * 70)
date_cols = []
for col in df.columns:
    if 'date' in col.lower():
        date_cols.append(col)
    elif df[col].dtype == object:
        sample = df[col].dropna().head(5).tolist()
        for v in sample:
            if isinstance(v, str) and ('/' in v) and len(v) > 5:
                try:
                    pd.to_datetime(v)
                    date_cols.append(col)
                    break
                except Exception:
                    pass

date_cols = list(dict.fromkeys(date_cols))
print(f"Date-like columns found: {date_cols}")
print()
date_summaries = []
for col in date_cols:
    try:
        parsed = pd.to_datetime(df[col], errors='coerce')
        min_d = parsed.min()
        max_d = parsed.max()
        day_range = (max_d - min_d).days if pd.notna(min_d) and pd.notna(max_d) else 'N/A'
        by_year = parsed.dt.year.value_counts().sort_index()
        print(f"  Column: {col}")
        print(f"    min={min_d}  max={max_d}  day_range={day_range}")
        print(f"    Records by year:")
        print(by_year.to_string())
        print()
        date_summaries.append({
            'col': col, 'min': str(min_d), 'max': str(max_d),
            'day_range': day_range, 'by_year': by_year.to_dict()
        })
    except Exception as e:
        print(f"  {col}: could not parse — {e}")

# ── STEP 4: KEY FIELD VALUE COUNTS ────────────────────────────────────────────
print("=" * 70)
print("STEP 4 — KEY FIELD SAMPLES (top 10 value counts)")
print("=" * 70)
key_fields = [
    'Shipping Mode', 'Delivery Status', 'Late_delivery_risk',
    'Type', 'Market', 'Order Region', 'Customer Segment',
    'Category Name', 'Order Status'
]
for kf in key_fields:
    if kf in df.columns:
        print(f"── {kf} ──")
        print(df[kf].value_counts().head(10).to_string())
        print()
    else:
        print(f"── {kf} — NOT FOUND IN DATASET ──")
        print()

# ── STEP 5: WRITE SCHEMA REGISTRY ─────────────────────────────────────────────
print("=" * 70)
print("STEP 5 — Writing docs/schema_registry.md")
print("=" * 70)

lines = []
lines.append("# Schema Registry — populated by Prompt 1\n\n")
lines.append(f"**Dataset:** DataCoSupplyChainDataset.csv  \n")
lines.append(f"**Rows:** {df.shape[0]:,}  **Columns:** {df.shape[1]}  \n")
lines.append(f"**Memory:** {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB  \n\n")

lines.append("## Full Column Profiling\n\n")
lines.append("| Column | dtype | null_count | null_pct | nunique | uniqueness_ratio | flags |\n")
lines.append("|--------|-------|-----------|---------|---------|-----------------|-------|\n")
for _, r in audit.iterrows():
    lines.append(f"| {r['column']} | {r['dtype']} | {r['null_count']} | {r['null_pct']}% | {r['nunique']} | {r['uniqueness_ratio']} | {r['flags']} |\n")

lines.append("\n## Date Field Summary\n\n")
for ds in date_summaries:
    lines.append(f"### {ds['col']}\n")
    lines.append(f"- min: {ds['min']}\n")
    lines.append(f"- max: {ds['max']}\n")
    lines.append(f"- day range: {ds['day_range']}\n")
    lines.append(f"- records by year: {ds['by_year']}\n\n")

lines.append("## Known Issue Columns — Verification\n\n")

pd_col = 'Product Description'
if pd_col in df.columns:
    pct = df[pd_col].isnull().sum() / n * 100
    match = '✓ matches expectation' if pct > 70 else '⚠️ differs from expectation'
    lines.append(f"- **Product Description**: null_pct = {pct:.2f}% (expected ~75%) {match}\n")
else:
    lines.append("- **Product Description**: column NOT FOUND in dataset\n")

for ozc in ['Order Zipcode', 'Order Zip Code']:
    if ozc in df.columns:
        pct = df[ozc].isnull().sum() / n * 100
        match = '✓ matches expectation' if pct > 70 else '⚠️ differs from expectation'
        lines.append(f"- **{ozc}**: null_pct = {pct:.2f}% (expected ~75%) {match}\n")
        break
else:
    lines.append("- **Order Zip Code / Order Zipcode**: column NOT FOUND\n")

ps_col = 'Product Status'
if ps_col in df.columns:
    nu = int(df[ps_col].nunique())
    vals = df[ps_col].unique().tolist()
    zv = 'ZERO VARIANCE [!]' if nu == 1 else 'has variance'
    lines.append(f"- **Product Status**: nunique = {nu}, values = {vals} — {zv}\n")
else:
    lines.append("- **Product Status**: column NOT FOUND\n")

with open(os.path.join(DOCS, 'schema_registry.md'), 'w') as f:
    f.writelines(lines)

print("schema_registry.md written successfully.")
print()
print("=" * 70)
print("SCHEMA PROFILING COMPLETE")
print("=" * 70)
