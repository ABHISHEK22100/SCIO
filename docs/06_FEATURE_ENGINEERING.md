# DE-07: Feature Engineering

## 1. Objective

Create meaningful business features from the integrated Olist dataset to support delivery performance analytics and late delivery prediction.

## 2. Input Dataset

- Dataset: Olist Integrated Order Item Dataset
- Source: `data/processed/olist/order_item_transformed.parquet`
- Initial Shape: 112,650 rows × 41 columns.

## 3. Target Definition

Target variable:

`is_late_delivery`

This variable identifies whether an order was delivered later than its estimated delivery date.

Target distribution at order level:

| Target | Orders | Percentage |
|---|---:|---:|
| On Time (0) | 88,649 | 89.85% |
| Late (1) | 7,827 | 7.93% |
| Missing | 2,190 | 2.22% |
| Total | 98,666 | 100% |

Orders without a valid delivery outcome retain a missing target.

## 4. Feature Engineering

### 4.1 Order Timing Features

Created from `order_purchase_timestamp`:

- `purchase_hour`
- `purchase_day_of_week`
- `purchase_month`

Purpose: Capture temporal purchasing patterns.

### 4.2 Delivery Commitment Features

Created from existing order timestamps:

- `promised_delivery_days`
- `seller_shipping_days`

Purpose: Represent delivery commitment and seller processing time.

### 4.3 Delivery Outcome Features

The following historical outcome variables were created during Data Transformation:

- `delivery_time_days`
- `delivery_delay_days`
- `is_late_delivery`

These variables describe actual delivery outcomes and must not be used as prediction-time input features.

## 5. Order-Level Aggregation

The integrated order-item dataset contains multiple records for individual orders.

To create an order-level analytical dataset, records were grouped by `order_id`.

Output:

- Unique orders: 98,666
- Final shape: 98,666 rows × 14 columns.
- Each row represents one unique order.

The output was saved as:

`data/processed/olist/order_level_features.parquet`

## 6. Data Leakage Prevention

Features containing information unavailable at the intended prediction time must be excluded from model inputs.

Actual delivery outcomes and other post-purchase information must not be used to predict late delivery.

Target and leakage columns were classified separately from identifiers and candidate input features.

## 7. Validation

The following checks were completed:

- Target column existence verified.
- Leakage and identifier column classification verified.
- Order-level aggregation completed.
- Unique order count verified.
- Output dataset saved successfully.
- Reloaded dataset shape and column names validated.
- `order_id` uniqueness validated.

Final order-level validation: PASSED.

## 8. Output Artifact

File:

`data/processed/olist/order_level_features.parquet`

Shape:

98,666 rows × 14 columns.

## 9. Status

DE-07 Feature Engineering: IMPLEMENTATION COMPLETED.

Documentation and final phase review pending.