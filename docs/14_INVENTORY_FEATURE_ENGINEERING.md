# DE/FE — Synthetic Inventory Feature Engineering

## 1. Objective

Prepare an engineered inventory dataset for inventory analytics, demand intelligence and future replenishment optimization.

The objective is to derive meaningful business features while maintaining data quality, reproducibility and awareness of temporal data leakage.

## 2. Dataset Information

**Source:** `data/processed/inventory/inventory.parquet`

| Property | Value |
|---|---:|
| Rows | 91,250 |
| Original Columns | 15 |
| Final Columns | 29 |
| Unique SKUs | 50 |
| Warehouses | 5 |
| Suppliers | 10 |
| Regions | 4 |
| Unique Dates | 365 |
| Missing Values | 0 |
| Duplicate Records | 0 |

Dataset period: 2024-01-01 to 2024-12-30.

Note: 2024 is a leap year, but 2024-12-31 is absent from the dataset. No synthetic records were fabricated to fill this gap.

The dataset is synthetic and should not be treated as evidence of real-world operational performance.

## 3. Data Grain

Primary grain:

`Date + SKU_ID + Warehouse_ID`

Total combinations: 250.

Each combination contains exactly 365 records.

Each SKU-Warehouse combination has one consistent supplier mapping.

## 4. Engineered Features

### A. Reorder Point Features

**Below_Reorder_Point**

Indicates whether inventory is at or below the reorder point.

Formula:

`Inventory_Level <= Reorder_Point`

**Inventory_Above_ROP**

Measures the difference between current inventory and reorder point.

Formula:

`Inventory_Level - Reorder_Point`

### B. Financial Features

**Profit_Margin_Per_Unit**

`Unit_Price - Unit_Cost`

Represents unit-level gross margin proxy, excluding operating expenses and other costs.

**Inventory_Value**

`Inventory_Level * Unit_Cost`

Represents estimated inventory value at unit cost.

### C. Replenishment Feature

**Has_Replenishment_Order**

Binary indicator:

`Order_Quantity > 0`

Identifies records with a non-zero replenishment quantity.

Its availability at prediction time must be verified before using it as a model input.

### D. Inventory Coverage Features

**Avg_Daily_Demand**

Calculated using the full-year average Units_Sold for each SKU-Warehouse combination.

The average daily demand was calculated separately for each SKU-Warehouse combination using the complete 2024 historical period.

The resulting average is a retrospective descriptive statistic, not a point-in-time demand estimate.

Inventory coverage therefore represents retrospective coverage based on full-year average demand, rather than a historically available prediction-time feature.

**Inventory_Coverage_Days**

`Inventory_Level / Avg_Daily_Demand`

Represents retrospective inventory coverage in days.

Important: Both features use full-year information. They must not be used directly in historical prediction experiments because they introduce temporal leakage.

### E. Calendar Features

- Year
- Month
- Day
- Day_of_Week
- Day_of_Year
- Quarter
- Is_Weekend
Since the dataset contains records only from 2024, Year does not provide useful variation for model training and should be excluded from predictive feature candidates.

These features represent calendar information derived from Date.

Year is constant because the dataset covers only 2024.

## 5. Data Quality and Validation

| Validation | Result |
|---|---|
| Missing values | 0 |
| Duplicate records | 0 |
| SKU-Warehouse combinations | 250 |
| Records per combination | 365 |
| Supplier mapping consistency | Valid |
| Constant Stockout_Flag | Identified |
| Constant Year | Identified |
| Final dataset shape | 91,250 × 29 |

## 6. Important Business Findings

Note: Average inventory coverage is a descriptive statistic derived from full-year actual demand. It must not be interpreted as a leakage-safe historical prediction feature.
- Approximately 5.52% of records are at or below the reorder point.
- Approximately 5.51% of records contain a non-zero replenishment order.
- Average inventory coverage is approximately 23.52 days.
- Average unit margin proxy is approximately 6.06.
- Average inventory value is approximately 5,756.10.

These findings describe the supplied synthetic dataset and are not real-world operational benchmarks.

## 7. Leakage and Modeling Limitations

1. Stockout_Flag is constant zero and cannot support meaningful supervised stockout classification.
2. Demand_Forecast has high correlation with actual sales, but its generation methodology is unknown.
3. Avg_Daily_Demand uses full-year actual sales and creates temporal leakage for historical prediction.
4. Inventory_Coverage_Days inherits the same temporal leakage limitation.
5. Order_Quantity may represent a replenishment decision and requires prediction-time availability verification.
6. Inventory_Level and other operational variables must be checked against the intended prediction timestamp.
7. Demand forecasting and replenishment decisions require separate target definitions.
8. Engineered features must be evaluated against a clearly defined prediction timestamp to ensure that all input variables were available when the prediction would have been made.
## 8. Output Artifact

**File:**

`data/processed/inventory/features/inventory_features.parquet`

**Shape:** 91,250 × 29

Verification:
- Saved dataset shape matches expected shape.
- Column names match the engineered DataFrame.
- Reloaded data matches the original engineered DataFrame.

## 9. Final Status

Synthetic Inventory Feature Engineering: COMPLETE.

Final artifact saved and verified.

Future modeling requires a clearly defined prediction objective, valid target variable and leakage-safe feature availability.