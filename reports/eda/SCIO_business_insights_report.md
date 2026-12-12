# SCIO — Supply Chain Business Insights Report

## 1. Project Overview

SCIO (Supply Chain Intelligence & Optimization Platform) is an end-to-end data-driven project designed to analyze supply-chain operations, identify business challenges and establish a foundation for predictive analytics and optimization.

## 2. Analytical Scope

This report consolidates findings from four datasets:

1. Olist E-Commerce Dataset
2. Store Item Demand Forecasting Dataset
3. Synthetic Inventory Dataset
4. Automotive Supply Chain Dataset

## 3. Report Objectives

- Consolidate important analytical findings.
- Identify operational inefficiencies and potential business risks.
- Translate statistical observations into business insights.
- Document dataset limitations and analytical constraints.
- Establish a foundation for subsequent ML and optimization modules.

## 4. Analysis Framework

Business Understanding → Data Understanding → EDA → Business Analytics → Business Insights → Recommendations

## 5. Olist E-Commerce — Business Insights

### 5.1 Order & Delivery Performance

- Total unique orders analyzed: 98,666.
- Valid delivered-order SLA cohort: 96,470.
- 93.23% of orders were delivered on or before the estimated delivery date.
- 6.77% of orders were delivered late.
- Average late-delivery severity was 10.62 days, with a median of 7 days.

### 5.2 Geographic Delivery Performance

- Inter-state orders had an observed late-delivery rate of 8.06%.
- Intra-state orders had an observed late-delivery rate of 4.52%.
- Inter-state orders showed a higher late-delivery rate in the analyzed dataset.

### 5.3 Customer Review Analysis

- Average review score: 4.086.
- Delivery delays showed an association with customer review scores.

### 5.4 Business Implications

1. Delivery delays represent an opportunity to improve logistics performance.
2. Inter-state deliveries deserve further investigation because their observed late-delivery rate was higher.
3. Delivery experience and customer satisfaction should be monitored together.
4. Delivery delay prediction can help identify potentially delayed orders.

### 5.5 Analytical Limitations

- Observed associations do not establish causation.
- Historical e-commerce data does not guarantee future delivery performance.
- Findings are specific to the analyzed dataset and period.

## 6. Store Item Demand Forecasting — Business Insights

### 6.1 Dataset Overview

- Total observations: 913,000.
- Historical period: 2013–2017.
- Total stores: 10.
- Total unique items: 50.
- Total store-item combinations: 500.
- Total recorded sales: 47,704,512 units.
- Each store-item combination contains 1,826 daily observations.

### 6.2 Demand Patterns

- July recorded the highest average monthly demand.
- January recorded the lowest average monthly demand.
- Demand distribution showed positive skewness of approximately 0.8671.
- Only one zero-demand observation was found across the dataset.

### 6.3 Business Implications

1. Historical demand patterns can support future demand forecasting.
2. Monthly demand variations should be considered during inventory planning.
3. Store-item-level forecasting can support more granular replenishment decisions.
4. Forecasting models should be evaluated using chronological validation rather than random splitting.

### 6.4 Analytical Limitations

- The historical dataset covers 2013–2017; future demand patterns may differ.
- Monthly averages alone do not establish the cause of seasonal variations.
- Forecast accuracy must be established through model evaluation.
- Test dataset targets must not be used during training or exploratory analysis.

## 7. Inventory Intelligence — Business Insights

### 7.1 Dataset Overview

- Total observations: 91,250.
- Unique SKUs: 50.
- Warehouses: 5.
- Suppliers: 10.
- Regions: 4.
- Historical period: 365 days.
- Dataset type: Synthetic inventory dataset.

### 7.2 Inventory Findings

- Average inventory level: 471.52 units.
- Average daily units sold: 20.05.
- Average demand forecast: 20.08.
- Average supplier lead time: 7.98 days.
- 5,041 records (5.52%) had inventory at or below the reorder point.
- All 5,041 records had zero same-day order quantity.

### 7.3 Stockout Analysis

- `Stockout_Flag` contains only zero values.
- Therefore, this dataset cannot support meaningful supervised stockout classification.
- Among 5,041 low-inventory records, 5,027 were followed by a non-zero next-day order quantity.
- The remaining 14 records belong to the final dataset date and are right-censored.

### 7.4 Business Implications

1. Reorder-point monitoring can help identify inventory replenishment situations.
2. Supplier lead time should be considered when planning replenishment.
3. Inventory levels and demand forecasts can support inventory planning.
4. Stockout prediction requires reliable stockout labels and sufficient positive examples.

### 7.5 Analytical Limitations

- The dataset is synthetic and should not be treated as verified real-world operational data.
- Constant `Stockout_Flag` prevents meaningful stockout model training.
- High zero frequency in `Order_Quantity` requires careful interpretation.
- Observed correlations do not establish causation.

## 8. Automotive Supply Chain — Business Insights

### 8.1 Network Overview

- 12 supply-chain nodes.
- 11 transportation routes with capacity information.
- 28,049 products in the product master.
- 28,000 products have direct demand records.
- Demand data covers 14 periods (61–74).

### 8.2 BOM & Material Requirements

- 87,059 original BOM relationships.
- 49 self-loop records were excluded from analysis.
- 87,010 BOM relationships were considered for material requirement calculations.
- 49 unique components were identified.
- Five components have their own subcomponent requirements.
- Gross material requirements were calculated across 14 periods.

### 8.3 Initial Inventory

- Total initial inventory: 23,912 units.
- Inventory records cover 45 products across 5 nodes.
- All safety stock values are zero.

### 8.4 Production & Operations

- 15 production and operation records.
- Most operations have an input-output ratio of 1.
- Battery production has an input-output ratio of 0.05 (20 input components per output battery).

### 8.5 Transportation & Capacity

- 11 routes have capacity information across 14 periods.
- Product-level planned flows cover 2 routes across 10 periods.
- Engine route planned flow: 2,000 units per period.
- Gear route planned flow: 2,000 units per period.
- Both routes have a recorded capacity of 2,100 units per period.
- Capacity utilization on both routes: 95.24%.

### 8.6 Business Implications

1. BOM-based gross material requirements can support material planning.
2. Initial inventory information provides a starting point for inventory optimization.
3. Engine and gear routes have limited remaining capacity under recorded planned flows.
4. Network optimization could consider inventory, production, demand and transportation constraints together.

### 8.7 Analytical Limitations

- Demand data does not provide repeated product-level time-series observations.
- Product-level planned flows cover fewer periods than route capacity.
- Planned flows are available for only two routes.
- Zero safety-stock values limit safety-stock analysis.
- BOM self-loop records require clarification before operational use.
- The meanings of alpha and beta parameters are not documented.
- The dataset's real-world operational representativeness has not been verified.

## 9. Cross-Dataset Business Insights

### 9.1 Demand Intelligence

- Historical demand analysis provides a foundation for demand forecasting.
- Store-item-level demand patterns can support replenishment planning.
- Automotive demand data has limited temporal depth at the individual product level.

### 9.2 Inventory Intelligence

- Inventory monitoring can help identify products approaching reorder points.
- Supplier lead time should be considered during replenishment planning.
- Reliable stockout labels are essential for developing stockout prediction models.

### 9.3 Delivery & Logistics Intelligence

- Olist analysis identified higher observed late-delivery rates for inter-state orders.
- Delivery delay prediction can help identify potentially delayed orders.
- Transportation capacity constraints should be considered during network planning.

### 9.4 Supply Chain Optimization

- Demand forecasts can provide inputs for inventory planning.
- BOM structures can support gross material requirement calculations.
- Initial inventory and transportation capacity can contribute to network optimization.
- Production and logistics decisions should be evaluated together.

## 10. Strategic Recommendations

| Business Area | Strategic Recommendation |
|---|---|
| Demand Forecasting | Develop and evaluate store-item-level forecasting models. |
| Delivery Performance | Develop a delivery delay prediction system. |
| Inventory Management | Implement reorder-point monitoring and inventory intelligence. |
| Stockout Prediction | Obtain reliable stockout labels before supervised model development. |
| Material Planning | Use BOM-based gross material requirements. |
| Network Optimization | Evaluate production, inventory and transportation constraints together. |

## 11. Overall Conclusion

The SCIO analytical phase establishes a foundation for building an intelligent supply-chain platform.

The analysis identifies opportunities in demand forecasting, delivery prediction, inventory intelligence, material planning and network optimization.

The next development phase will focus on converting validated analytical findings into reusable machine learning and optimization components.

All recommendations must be validated using appropriate data, model evaluation and operational constraints before real-world implementation.


```python

```
