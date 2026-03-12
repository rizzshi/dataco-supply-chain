# Cleaning Decisions — one entry per decision made

**Source:** docs/schema_registry.md  
**Original:** 180,519 rows x 53 columns  
**Cleaned:** 180,519 rows x 49 columns  

---

## Decision 1

**COLUMN:** Product Description  
**DECISION:** A — DROP COLUMN  
**REASON:** null_pct = 100.0% (> 75% threshold) — confirmed in schema_registry.md; column carries zero analytical value.  
**ACTION:** df.drop(columns=["Product Description"], inplace=True)  

---

## Decision 2

**COLUMN:** Order Zipcode  
**DECISION:** A — DROP COLUMN  
**REASON:** null_pct = 86.24% (> 75% threshold) — confirmed in schema_registry.md; insufficient coverage for analysis.  
**ACTION:** df.drop(columns=["Order Zipcode"], inplace=True)  

---

## Decision 3

**COLUMN:** Product Status  
**DECISION:** A — DROP COLUMN  
**REASON:** nunique = 1, all values = 0 — confirmed zero variance in schema_registry.md; no discriminatory power.  
**ACTION:** df.drop(columns=["Product Status"], inplace=True)  

---

## Decision 4

**COLUMN:** Customer Email  
**DECISION:** A — DROP COLUMN  
**REASON:** nunique = 1 — all values are "XXXXXXXXX" (masked/anonymised constant); zero analytical value.  
**ACTION:** df.drop(columns=["Customer Email"], inplace=True)  

---

## Decision 5

**COLUMN:** Customer Password  
**DECISION:** A — DROP COLUMN  
**REASON:** nunique = 1 — all values are the same masked constant; zero analytical value and PII risk.  
**ACTION:** df.drop(columns=["Customer Password"], inplace=True)  

---

## Decision 6

**COLUMN:** Order City / Order Country / Customer City / Order State (Spanish names)  
**DECISION:** E — DEFER  
**REASON:** City and country names in Spanish confirmed in head(3) — no verified translation mapping available.  
**ACTION:** No action taken. Columns left unchanged.  

---

## Decision 7

**COLUMN:** Customer Lname  
**DECISION:** B — KEEP WITH FLAG  
**REASON:** null_count = 8 (0.00%) — trivially small; column kept, boolean flag column added.  
**ACTION:** df["Customer Lname_null_flag"] = df["Customer Lname"].isnull().astype(int)  

---

## Decision 8

**COLUMN:** All remaining 48 columns  
**DECISION:** D — KEEP AS-IS  
**REASON:** null_pct = 0.0% and no variance issues confirmed in schema_registry.md.  
**ACTION:** No action taken.  

---

## Decision 9

**COLUMN:** Order Id + Order Item Id (composite key)  
**DECISION:** D — KEEP AS-IS  
**REASON:** 0 duplicate rows found on composite key Order Id + Order Item Id.  
**ACTION:** No action taken.  

---


## Translation Decision

**COLUMN:** Order City / Order Country / Customer City / Customer State / Order State  
**DECISION:** E — DEFER  
**REASON:** Translation deferred — no verified mapping available  
**ACTION:** Columns left unchanged.  

