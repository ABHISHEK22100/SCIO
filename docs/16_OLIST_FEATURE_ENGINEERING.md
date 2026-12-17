# DE-07 — Olist Feature Engineering

## 1. Objective

Prepare an order-level feature dataset for supervised machine learning, with the objective of predicting late delivery.

The feature engineering process focuses on:
- Order-level aggregation.
- Temporal feature extraction.
- Delivery commitment features.
- Business-oriented order features.
- Target validation.
- Leakage prevention.
- Reproducible feature artifacts.

## 2. Dataset Overview

**Source:** Olist Brazilian E-Commerce Dataset

**Primary input:**
`data/processed/olist/order_item_transformed.parquet`

| Attribute | Value |
|---|---:|
| Initial item-level records | 112,650 |
| Complete order-level records | 98,666 |
| Unique orders | 98,666 |
| Labeled orders | 96,476 |
| Unlabeled orders | 2,190 |
| Final model candidate columns | 10 |

The modeling grain is one row per order.Each order is represented by a single aggregated record. Item-level information is consolidated using order_id to ensure one-to-one alignment between the modeling record and the delivery outcome.

The final model candidate contains nine predictive features and one target column.

## 3. Order-Level Feature Engineering

Item-level records were aggregated using `order_id`.

### 3.1 Temporal Features

| Feature | Description |
|---|---|
| `purchase_hour` | Hour of order placement |
| `purchase_day_of_week` | Day of the week |
| `purchase_month` | Month of order placement |

### 3.2 Delivery Commitment Feature

`promised_delivery_days` was calculated as:

```python
(
    order_estimated_delivery_date
    - order_purchase_timestamp
).dt.total_seconds() / 86400
```

This represents the estimated delivery commitment in days.

**Availability assumption:** The estimated delivery date is assumed to be available at checkout. This assumption must be verified when implementing the production prediction workflow.

### 3.3 Order and Commercial Features

| Feature | Aggregation | Description |
|---|---|---|
| `order_item_count` | Count | Number of order items |
| `total_item_price` | Sum | Total item price |
| `total_freight_value` | Sum | Total freight value |
| `unique_seller_count` | Nunique | Number of distinct sellers |
| `unique_product_categories` | Nunique | Number of distinct product categories |

### Prediction-Time Availability

The order and commercial features are intended to represent information available when the customer places an order.

These include:
- Order item count.
- Total item price.
- Total freight value.
- Number of unique sellers.
- Number of unique product categories.

Their availability must be verified against the actual production prediction workflow before deployment.

## 4. Target Variable

**Target:** `is_late_delivery`

| Value | Meaning |
|---|---|
| 0 | On-time delivery |
| 1 | Late delivery |
| Missing | Target unavailable |

### Target Distribution

| Target | Records | Percentage of labeled records |
|---|---:|---:|
| 0 | 88,649 | 91.89% |
| 1 | 7,827 | 8.11% |
| Total | 96,476 | 100% |

The dataset has class imbalance.

Missing target values were not imputed as on-time deliveries.

### Dataset Separation

| Dataset | Shape | Purpose |
|---|---:|---|
| Complete order-level dataset | 98,666 × 14 | Full analytical dataset |
| Labeled dataset | 96,476 × 14 | Supervised learning candidate |
| Unlabeled dataset | 2,190 × 14 | Records without valid target labels |

## 5. Data Leakage Audit

The prediction scenario is defined as:

**Predict whether an order will be delivered late using information available at order placement.**

### 5.1 Excluded Features

| Feature | Reason |
|---|---|
| `mean_seller_shipping_days` | Derived from seller shipping deadlines; provenance and anomalies require caution |
| `max_seller_shipping_days` | Same issue; highly sensitive to extreme values |
| `order_delivered_carrier_date` | Post-order information |
| `order_delivered_customer_date` | Actual delivery outcome information |

### 5.2 Seller Shipping Deadline Investigation

Seller shipping days were calculated as:

```python
(
    shipping_limit_date
    - order_purchase_timestamp
).dt.total_seconds() / 86400
```

Investigation results:

| Check | Result |
|---|---:|
| Shipping deadline after estimated delivery | 372 |
| Shipping deadline before purchase | 0 |
| Records with seller shipping days > 30 | 239 |
| 90th percentile | 10.00 days |
| 95th percentile | 12.03 days |
| 99th percentile | 19.01 days |
| 99.9th percentile | 36.51 days |
| Maximum | 1,056.04 days |

The extreme values indicate suspicious timestamp relationships.

Both seller shipping summary features were excluded from the current modeling candidate.

No records were deleted or modified merely to eliminate these anomalies.

## 6. Final Model Candidate

**Artifact:**

`data/processed/olist/features/order_level_model_candidate.parquet`

**Shape:** 96,476 rows × 10 columns.

### Final Feature List

1. `purchase_hour`
2. `purchase_day_of_week`
3. `purchase_month`
4. `promised_delivery_days`
5. `order_item_count`
6. `total_item_price`
7. `total_freight_value`
8. `unique_seller_count`
9. `unique_product_categories`
10. `is_late_delivery` — target

### Predictor and Target Separation

- Predictive input features: 9
- Target variable: 1 (`is_late_delivery`)
- Identifier: `order_id` (excluded)
- Timestamp metadata: `order_purchase_timestamp` (preserved separately for chronological validation)

The target variable must never be included in the model's input feature matrix.

The following columns were excluded from model inputs:

- `order_id` — identifier.
- `order_purchase_timestamp` — retained as metadata for chronological splitting.
- `mean_seller_shipping_days` — excluded feature.
- `max_seller_shipping_days` — excluded feature.

## 7. Artifact Storage

| Artifact | Location |
|---|---|
| Labeled dataset | `data/processed/olist/features/order_level_labeled.parquet` |
| Unlabeled dataset | `data/processed/olist/features/order_level_unlabeled.parquet` |
| Final model candidate | `data/processed/olist/features/order_level_model_candidate.parquet` |

All three artifacts were saved and successfully reloaded.

## 8. Validation Results

| Validation | Result |
|---|---|
| Unique order-level grain | Passed |
| Labeled/unlabeled separation | Passed |
| Missing target in labeled dataset | 0 |
| Missing values in model candidate | 0 |
| Identifier exclusion | Passed |
| Timestamp metadata exclusion | Passed |
| Suspicious shipping feature exclusion | Passed |
| Candidate shape verification | Passed |
| Parquet save and reload | Passed |

## 9. Limitations and Assumptions

1. The estimated delivery commitment is assumed to be available at checkout.
2. Historical feature availability must be verified before production deployment.
3. The seller shipping deadline fields contain extreme anomalies.
4. The target is imbalanced, with late deliveries representing approximately 8.11% of labeled records.
5. The dataset represents historical e-commerce transactions; production performance may differ.

## 10. Phase 5 Preparation

The dataset is ready as a supervised learning candidate.

Recommended evaluation metrics:

- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC
- Confusion Matrix

Recall for the late-delivery class will be particularly important because missed late deliveries can negatively affect supply-chain operations.

No model performance metrics have been generated during this feature engineering phase.

---

**Status: Olist Feature Engineering — Completed**

**Next Phase:** Machine Learning Development and Baseline Modeling.