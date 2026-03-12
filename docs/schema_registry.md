# Schema Registry — populated by Prompt 1

**Dataset:** DataCoSupplyChainDataset.csv  
**Rows:** 180,519  **Columns:** 53  
**Memory:** 128.28 MB  

## Full Column Profiling

| Column | dtype | null_count | null_pct | nunique | uniqueness_ratio | flags |
|--------|-------|-----------|---------|---------|-----------------|-------|
| Product Description | float64 | 180519 | 100.0% | 0 | 0.0 | HIGH NULL [!] |
| Order Zipcode | float64 | 155679 | 86.24% | 609 | 0.0034 | HIGH NULL [!] |
| Type | str | 0 | 0.0% | 4 | 0.0 |  |
| Order Profit Per Order | float64 | 0 | 0.0% | 21998 | 0.1219 |  |
| Order Id | int64 | 0 | 0.0% | 65752 | 0.3642 |  |
| Order Item Cardprod Id | int64 | 0 | 0.0% | 118 | 0.0007 |  |
| Order Item Discount | float64 | 0 | 0.0% | 1017 | 0.0056 |  |
| Order Item Discount Rate | float64 | 0 | 0.0% | 18 | 0.0001 |  |
| Order Item Id | int64 | 0 | 0.0% | 180519 | 1.0 |  |
| Order Item Product Price | float64 | 0 | 0.0% | 75 | 0.0004 |  |
| Order Item Profit Ratio | float64 | 0 | 0.0% | 162 | 0.0009 |  |
| Order Item Quantity | int64 | 0 | 0.0% | 5 | 0.0 |  |
| Sales | float64 | 0 | 0.0% | 193 | 0.0011 |  |
| Order Item Total | float64 | 0 | 0.0% | 2927 | 0.0162 |  |
| Order Region | str | 0 | 0.0% | 23 | 0.0001 |  |
| Order Customer Id | int64 | 0 | 0.0% | 20652 | 0.1144 |  |
| Order State | str | 0 | 0.0% | 1089 | 0.006 |  |
| Order Status | str | 0 | 0.0% | 9 | 0.0 |  |
| Product Card Id | int64 | 0 | 0.0% | 118 | 0.0007 |  |
| Product Category Id | int64 | 0 | 0.0% | 51 | 0.0003 |  |
| Product Image | str | 0 | 0.0% | 118 | 0.0007 |  |
| Product Name | str | 0 | 0.0% | 118 | 0.0007 |  |
| Product Price | float64 | 0 | 0.0% | 75 | 0.0004 |  |
| Product Status | int64 | 0 | 0.0% | 1 | 0.0 | ZERO VARIANCE [!] |
| shipping date (DateOrders) | str | 0 | 0.0% | 63701 | 0.3529 |  |
| order date (DateOrders) | str | 0 | 0.0% | 65752 | 0.3642 |  |
| Order Country | str | 0 | 0.0% | 164 | 0.0009 |  |
| Days for shipping (real) | int64 | 0 | 0.0% | 7 | 0.0 |  |
| Order City | str | 0 | 0.0% | 3597 | 0.0199 |  |
| Days for shipment (scheduled) | int64 | 0 | 0.0% | 4 | 0.0 |  |
| Benefit per order | float64 | 0 | 0.0% | 21998 | 0.1219 |  |
| Sales per customer | float64 | 0 | 0.0% | 2927 | 0.0162 |  |
| Delivery Status | str | 0 | 0.0% | 4 | 0.0 |  |
| Late_delivery_risk | int64 | 0 | 0.0% | 2 | 0.0 |  |
| Category Id | int64 | 0 | 0.0% | 51 | 0.0003 |  |
| Category Name | str | 0 | 0.0% | 50 | 0.0003 |  |
| Customer City | str | 0 | 0.0% | 563 | 0.0031 |  |
| Customer Country | str | 0 | 0.0% | 2 | 0.0 |  |
| Customer Email | str | 0 | 0.0% | 1 | 0.0 | ZERO VARIANCE [!] |
| Customer Fname | str | 0 | 0.0% | 782 | 0.0043 |  |
| Customer Id | int64 | 0 | 0.0% | 20652 | 0.1144 |  |
| Customer Lname | str | 8 | 0.0% | 1109 | 0.0061 |  |
| Customer Password | str | 0 | 0.0% | 1 | 0.0 | ZERO VARIANCE [!] |
| Customer Segment | str | 0 | 0.0% | 3 | 0.0 |  |
| Customer State | str | 0 | 0.0% | 46 | 0.0003 |  |
| Customer Street | str | 0 | 0.0% | 7458 | 0.0413 |  |
| Customer Zipcode | float64 | 3 | 0.0% | 995 | 0.0055 |  |
| Department Id | int64 | 0 | 0.0% | 11 | 0.0001 |  |
| Department Name | str | 0 | 0.0% | 11 | 0.0001 |  |
| Latitude | float64 | 0 | 0.0% | 11250 | 0.0623 |  |
| Longitude | float64 | 0 | 0.0% | 4487 | 0.0249 |  |
| Market | str | 0 | 0.0% | 5 | 0.0 |  |
| Shipping Mode | str | 0 | 0.0% | 4 | 0.0 |  |

## Date Field Summary

### order date (DateOrders)
- min: 2015-01-01 00:00:00
- max: 2018-01-31 23:38:00
- day range: 1126
- records by year: {2015: 62650, 2016: 62550, 2017: 53196, 2018: 2123}

### shipping date (DateOrders)
- min: 2015-01-03 00:00:00
- max: 2018-02-06 22:14:00
- day range: 1130
- records by year: {2015: 62002, 2016: 62602, 2017: 53546, 2018: 2369}

## Known Issue Columns — Verification

- **Product Description**: null_pct = 100.00% (expected ~75%) ✓ matches expectation
- **Order Zipcode**: null_pct = 86.24% (expected ~75%) ✓ matches expectation
- **Product Status**: nunique = 1, values = [0] — ZERO VARIANCE [!]
