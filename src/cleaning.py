import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

RAW       = os.path.expanduser('~/dataco-supply-chain/data/raw')
PROCESSED = os.path.expanduser('~/dataco-supply-chain/data/processed')
DOCS      = os.path.expanduser('~/dataco-supply-chain/docs')

os.makedirs(PROCESSED, exist_ok=True)

# ── LOAD ──────────────────────────────────────────────────────────────────────
print("=" * 70)
print("LOADING RAW DATA")
print("=" * 70)
df = pd.read_csv(os.path.join(RAW, 'DataCoSupplyChainDataset.csv'),
                 encoding='latin-1', low_memory=False)
orig_rows = len(df)
orig_cols = len(df.columns)
print(f"Original: {orig_rows:,} rows x {orig_cols} columns")
print()

decisions = []

# ── DECISION A — DROP: Product Description (100% null) ────────────────────────
col = 'Product Description'
df.drop(columns=[col], inplace=True)
decisions.append({
    'COLUMN': col,
    'DECISION': 'A — DROP COLUMN',
    'REASON': f'null_pct = 100.0% (> 75% threshold) — confirmed in schema_registry.md; column carries zero analytical value.',
    'ACTION': f'df.drop(columns=["{col}"], inplace=True)'
})
print(f"[A] Dropped: {col} (100.0% null)")

# ── DECISION A — DROP: Order Zipcode (86.24% null) ────────────────────────────
col = 'Order Zipcode'
df.drop(columns=[col], inplace=True)
decisions.append({
    'COLUMN': col,
    'DECISION': 'A — DROP COLUMN',
    'REASON': 'null_pct = 86.24% (> 75% threshold) — confirmed in schema_registry.md; insufficient coverage for analysis.',
    'ACTION': f'df.drop(columns=["{col}"], inplace=True)'
})
print(f"[A] Dropped: {col} (86.24% null)")

# ── DECISION A — DROP: Product Status (zero variance, all = 0) ────────────────
col = 'Product Status'
df.drop(columns=[col], inplace=True)
decisions.append({
    'COLUMN': col,
    'DECISION': 'A — DROP COLUMN',
    'REASON': 'nunique = 1, all values = 0 — confirmed zero variance in schema_registry.md; no discriminatory power.',
    'ACTION': f'df.drop(columns=["{col}"], inplace=True)'
})
print(f"[A] Dropped: {col} (zero variance)")

# ── DECISION A — DROP: Customer Email (zero variance, all XXXXXXXXX) ──────────
col = 'Customer Email'
df.drop(columns=[col], inplace=True)
decisions.append({
    'COLUMN': col,
    'DECISION': 'A — DROP COLUMN',
    'REASON': 'nunique = 1 — all values are "XXXXXXXXX" (masked/anonymised constant); zero analytical value.',
    'ACTION': f'df.drop(columns=["{col}"], inplace=True)'
})
print(f"[A] Dropped: {col} (zero variance — all XXXXXXXXX)")

# ── DECISION A — DROP: Customer Password (zero variance, all masked) ──────────
col = 'Customer Password'
df.drop(columns=[col], inplace=True)
decisions.append({
    'COLUMN': col,
    'DECISION': 'A — DROP COLUMN',
    'REASON': 'nunique = 1 — all values are the same masked constant; zero analytical value and PII risk.',
    'ACTION': f'df.drop(columns=["{col}"], inplace=True)'
})
print(f"[A] Dropped: {col} (zero variance — all masked)")

# ── DECISION E — DEFER: Spanish city/country names ────────────────────────────
decisions.append({
    'COLUMN': 'Order City / Order Country / Customer City / Order State (Spanish names)',
    'DECISION': 'E — DEFER',
    'REASON': 'City and country names in Spanish confirmed in head(3) — no verified translation mapping available.',
    'ACTION': 'No action taken. Columns left unchanged.'
})
print("[E] Deferred: Spanish city/country names — no translation applied")

# ── DECISION B — KEEP WITH FLAG: Customer Lname (8 nulls) ─────────────────────
col = 'Customer Lname'
null_count = df[col].isnull().sum()
df[col + '_null_flag'] = df[col].isnull().astype(int)
decisions.append({
    'COLUMN': col,
    'DECISION': 'B — KEEP WITH FLAG',
    'REASON': f'null_count = {null_count} (0.00%) — trivially small; column kept, boolean flag column added.',
    'ACTION': f'df["Customer Lname_null_flag"] = df["Customer Lname"].isnull().astype(int)'
})
print(f"[B] Flagged: {col} ({null_count} nulls) — added Customer Lname_null_flag")

# ── DECISION D — KEEP AS-IS: all remaining columns ────────────────────────────
remaining_clean = [c for c in df.columns if '_null_flag' not in c and
                   c not in ['Product Description','Order Zipcode','Product Status',
                              'Customer Email','Customer Password']]
decisions.append({
    'COLUMN': f'All remaining {len(remaining_clean)} columns',
    'DECISION': 'D — KEEP AS-IS',
    'REASON': 'null_pct = 0.0% and no variance issues confirmed in schema_registry.md.',
    'ACTION': 'No action taken.'
})
print(f"[D] Kept as-is: {len(remaining_clean)} columns (0% nulls, no variance issues)")

# ── DUPLICATE CHECK ────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("DUPLICATE CHECK (composite key: Order Id + Order Item Id)")
print("=" * 70)
dupes = df.duplicated(subset=['Order Id', 'Order Item Id'], keep='first').sum()
print(f"Duplicate rows found: {dupes}")
if dupes > 0:
    df.drop_duplicates(subset=['Order Id', 'Order Item Id'], keep='first', inplace=True)
    decisions.append({
        'COLUMN': 'Order Id + Order Item Id (composite key)',
        'DECISION': 'A — DROP DUPLICATES',
        'REASON': f'{dupes} duplicate rows found on composite key Order Id + Order Item Id.',
        'ACTION': 'df.drop_duplicates(subset=["Order Id", "Order Item Id"], keep="first", inplace=True)'
    })
    print(f"Dropped {dupes} duplicate rows.")
else:
    decisions.append({
        'COLUMN': 'Order Id + Order Item Id (composite key)',
        'DECISION': 'D — KEEP AS-IS',
        'REASON': '0 duplicate rows found on composite key Order Id + Order Item Id.',
        'ACTION': 'No action taken.'
    })
    print("No duplicates — no action taken.")

# ── SUMMARY ───────────────────────────────────────────────────────────────────
print()
print("=" * 70)
print("CLEANING SUMMARY")
print("=" * 70)
clean_rows = len(df)
clean_cols = len(df.columns)
print(f"Original rows:    {orig_rows:,}")
print(f"Cleaned rows:     {clean_rows:,}")
print(f"Rows removed:     {orig_rows - clean_rows:,}")
print()
print(f"Original columns: {orig_cols}")
print(f"Cleaned columns:  {clean_cols}")
print(f"Columns removed:  {orig_cols - clean_cols} (dropped 5 + added 1 flag col)")

# ── SAVE CLEANED CSV ──────────────────────────────────────────────────────────
out_path = os.path.join(PROCESSED, 'dataco_cleaned.csv')
df.to_csv(out_path, index=False)
print()
print(f"Saved: {out_path}")
print(f"File size: {os.path.getsize(out_path)/1024**2:.2f} MB")

# ── WRITE CLEANING DECISIONS MD ───────────────────────────────────────────────
md_path = os.path.join(DOCS, 'cleaning_decisions.md')
with open(md_path, 'w') as f:
    f.write("# Cleaning Decisions — one entry per decision made\n\n")
    f.write(f"**Source:** docs/schema_registry.md  \n")
    f.write(f"**Original:** {orig_rows:,} rows x {orig_cols} columns  \n")
    f.write(f"**Cleaned:** {clean_rows:,} rows x {clean_cols} columns  \n\n")
    f.write("---\n\n")
    for i, d in enumerate(decisions, 1):
        f.write(f"## Decision {i}\n\n")
        for k, v in d.items():
            f.write(f"**{k}:** {v}  \n")
        f.write("\n---\n\n")
    f.write('\n## Translation Decision\n\n')
    f.write('**COLUMN:** Order City / Order Country / Customer City / Customer State / Order State  \n')
    f.write('**DECISION:** E — DEFER  \n')
    f.write('**REASON:** Translation deferred — no verified mapping available  \n')
    f.write('**ACTION:** Columns left unchanged.  \n\n')

print()
print(f"Saved: {md_path}")
print()
print("=" * 70)
print("PROMPT 2 — CLEANING COMPLETE")
print("=" * 70)
