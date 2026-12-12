
# SCIO — KPI Dictionary

## 1. Purpose

This document defines the business KPIs used in SCIO.
Each KPI includes its business meaning, calculation formula,
data source, aggregation grain, assumptions and limitations.

---

## 2. E-Commerce & Delivery KPIs (Olist)

### 2.1 Total Orders
- **Definition:** Number of distinct orders.
- **Formula:** COUNT(DISTINCT order_id)
- **Dataset:** Olist Orders
- **Unit:** Orders
- **Grain:** Order / time period
- **Limitation:** Order status filters must be specified.

### 2.2 GMV Proxy
- **Definition:** Total item-level sales value.
- **Formula:** SUM(order_item.price)
- **Dataset:** Olist Order Items
- **Unit:** Dataset currency (BRL)
- **Grain:** Order / product / period
- **Limitation:** Excludes freight and must not be confused with payment value.

### 2.3 On-Time Delivery Rate
- **Definition:** Percentage of eligible delivered orders delivered on or before the estimated date.
- **Formula:** (On-time delivered orders / eligible delivered orders) × 100
- **Required Columns:** order_status, order_delivered_customer_date, order_estimated_delivery_date
- **Dataset:** Olist Orders
- **Unit:** Percentage
- **Grain:** Order / period
- **Filters:** Delivered orders with both valid dates.
- **Implementation:** calculate_on_time_delivery_rate()
- **Observed Result:** 93.23%

### 2.4 Late Delivery Rate
- **Definition:** Percentage of eligible delivered orders delivered after the estimated date.
- **Formula:** (Late delivered orders / eligible delivered orders) × 100
- **Required Columns:** order_status, order_delivered_customer_date, order_estimated_delivery_date
- **Dataset:** Olist Orders
- **Unit:** Percentage
- **Grain:** Order / period
- **Filters:** Delivered orders with both valid dates.
- **Implementation:** calculate_late_delivery_rate()
- **Observed Result:** 6.77%

### 2.5 Delivery Lead Time
- **Definition:** Calendar days between order purchase and actual customer delivery.
- **Formula:** Actual delivery date − Purchase date
- **Dataset:** Olist Orders
- **Unit:** Calendar days
- **Grain:** Order
- **Filters:** Delivered orders with valid purchase and delivery dates only.
- **Limitation:** Exclude records with invalid dates.

### 2.6 Cancellation Rate
- **Definition:** Percentage of distinct orders that were cancelled.
- **Formula:** (Distinct cancelled orders / All distinct eligible orders) × 100
- **Dataset:** Olist Orders
- **Unit:** Percentage
- **Grain:** Order / period
- **Filters:** Use all distinct orders in the selected period as denominator.
- **Limitation:** Clearly document the selected observation period.

---

## 3. Demand Analytics KPIs

### 3.1 Demand Volume
- **Definition:** Total units sold during an observation period.
- **Formula:** SUM(sales)
- **Dataset:** Store Item Demand
- **Unit:** Units
- **Grain:** Store / item / period

### 3.2 Demand Volatility (CV)
- **Definition:** Relative variability of demand for each store-item combination.
- **Formula:** Sample Standard Deviation of Demand / Mean Demand
- **Dataset:** Store Item Demand
- **Unit:** Ratio
- **Grain:** Store-item combination
- **Method:** Use sample standard deviation (ddof=1).
- **Limitation:** CV is undefined when mean demand is zero.

### 3.3 Zero-Demand Frequency
- **Definition:** Proportion of observed periods with zero demand.
- **Formula:** (Zero-demand periods / Total observed periods) × 100
- **Dataset:** Store Item Demand
- **Unit:** Percentage
- **Grain:** Store-item combination

---

## 4. Inventory Analytics KPIs

### 4.1 Reorder Point Breach Frequency
- **Definition:** Share of observations where inventory is at or below reorder point.
- **Formula:** (Observations with Inventory Level <= Reorder Point / Eligible observations) × 100
- **Dataset:** Synthetic Inventory
- **Unit:** Percentage
- **Grain:** SKU / warehouse / observation period
- **Limitation:** Synthetic dataset; this is not a confirmed stockout rate.

### 4.2 Stockout Rate
- **Status:** Not reliable for this dataset.
- **Reason:** Stockout_Flag is constant at zero.
- **Limitation:** No meaningful stockout variation is available.

### 4.3 Inventory Turnover
- **Status:** Not calculated.
- **Reason:** Appropriate COGS data is unavailable.

---

## 5. Automotive Supply Chain KPIs

### 5.1 Planned Flow Capacity Utilization
- **Definition:** Ratio of planned flow to available capacity on a route during a specific period.
- **Formula:** (Planned Flow / Route Capacity) × 100
- **Dataset:** Automotive Supply Chain
- **Unit:** Percentage
- **Grain:** Route / period
- **Filters:** Match planned flow and capacity using the same route and period.
- **Limitation:** Current observed results cover only two routes with planned-flow records; they do not represent full-network utilization.
---

## 6. KPI Governance

- Use complete eligible records for official KPI calculations.
- Never silently use sampled data for official KPIs.
- Document filters and aggregation grain.
- Distinguish observed data from synthetic data.
- Do not calculate KPIs when required information is unavailable.
- Keep business definitions consistent across notebooks, APIs and dashboards.
