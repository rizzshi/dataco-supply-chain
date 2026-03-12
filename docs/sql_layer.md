# SQL Layer — one entry per view/table created

**Database:** data/sql/dataco.duckdb  
**Base table:** orders_raw (180,519 rows, 49 columns)  

---

## v_orders

**Purpose:** One row per order header — deduplicated on Order Id  
**Row count:** 65,752  
**Columns (16):** Order Id, Order Date (DateOrders), Ship Date (DateOrders), Order Status, Market, Order Region, Order Country, Order Customer Id, Customer Segment, Sales, Order Profit Per Order, Shipping Mode, Days for shipping (real), Days for shipment (scheduled), Late_delivery_risk, Delivery Status  
**Computed columns:** None (deduplication via GROUP BY + MIN)  

---

## v_order_items

**Purpose:** One row per order line item  
**Row count:** 180,519  
**Columns (10):** Order Id, Order Item Id, Product Name, Category Name, Department Name, Order Item Quantity, Order Item Total, Order Item Profit Ratio, Order Item Discount, Order Item Discount Rate  
**Computed columns:** None  

---

## v_customers

**Purpose:** Distinct customer records — deduplicated on Order Customer Id  
**Row count:** 20,652  
**Columns (7):** Order Customer Id, Customer City, Customer State, Customer Country, Customer Segment, Customer Fname, Customer Lname  
**Computed columns:** None (DISTINCT on Order Customer Id)  

---

## v_delivery_performance

**Purpose:** Delivery analysis table — one row per order item with computed delivery metrics  
**Row count:** 180,519  
**Columns (16):** Order Id, Order Date (DateOrders), Ship Date (DateOrders), Shipping Mode, Days for shipping (real), Days for shipment (scheduled), Delivery Status, Late_delivery_risk, Market, Order Region, Category Name, shipping_variance, is_late, order_year, order_month, order_yearmonth  
**Computed columns:** shipping_variance, is_late, order_year, order_month, order_yearmonth  

---

