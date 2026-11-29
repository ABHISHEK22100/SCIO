# DE-06: Data Transformation

## 1. Objective
Transform the integrated Olist order-item dataset into a standardized, business-ready dataset for downstream analytics and machine learning.

## 2. Input Dataset
- File: `data/processed/olist/order_item_base.parquet`
- Initial shape: 112,650 rows × 38 columns.

## 3. Transformations Performed

### 3.1 Data Type Standardization
- Converted `shipping_limit_date` into datetime.
- Standardized applicable numeric count columns using nullable integer types.
- Preserved missing values.

### 3.2 Column Standardization
- Resolved duplicate seller location columns after verifying that ZIP code, city and state values matched.
- Retained standardized seller column names.

### 3.3 Delivery Time Feature
Created `delivery_time_days`.

Formula:

`Delivery Timestamp - Purchase Timestamp`

Converted the duration into days.

Results:
- Valid records: 110,196
- Missing: 2,454
- Mean: 12.47 days
- Median: 10.18 days
- Negative values: 0

### 3.4 Delivery Delay Feature
Created `delivery_delay_days`.

Formula:

`Actual Delivery Date - Estimated Delivery Date`

Interpretation:
- Positive: Late delivery
- Negative: Early delivery
- Zero: On-time delivery

Results:
- Valid records: 110,196
- Missing: 2,454
- Mean: -11.33 days
- Median: -12.05 days

### 3.5 Late Delivery Target
Created `is_late_delivery`.

Classification:
- 1: Late delivery
- 0: On-time or early delivery
- NA: Delivery outcome unavailable

Results:
- On-time / Early: 101,481
- Late: 8,715
- Unknown: 2,454

Late delivery rate among records with known outcomes: approximately 7.91%.

## 4. Missing Value Strategy
Missing delivery outcomes were preserved.

No artificial values were imputed for undelivered orders.

## 5. Output Dataset
- File: `data/processed/olist/order_item_transformed.parquet`
- Final shape: 112,650 rows × 41 columns.
- Three new business features created.

## 6. Validation
- Dataset shape verified.
- Column names verified.
- Data types verified during persistence validation.
- New feature presence verified.
- Late delivery target counts verified after reload.
- Final validation: PASSED.

## 7. ML Considerations
`delivery_time_days`, `delivery_delay_days` and `is_late_delivery` are historical outcome variables.

Actual delivery information must not be used as prediction-time input features because it would introduce data leakage.

## 8. Status
DE-06 Data Transformation: IMPLEMENTATION AND VALIDATION COMPLETED.