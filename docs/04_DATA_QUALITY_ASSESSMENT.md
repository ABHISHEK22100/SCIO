# 04 — DATA QUALITY ASSESSMENT

## 1. Assessment Overview

SCIO Data Quality Assessment was performed on 25 ingested Parquet tables across four datasets.

| Metric | Result |
|---|---:|
| Tables assessed | 25 |
| Columns assessed | 126 |
| Total table records | 2,789,100 |
| Missing values | 153,259 |
| Exact duplicate rows | 261,831 |
| Successful files | 25 |
| Failed files | 0 |

## 2. Olist Dataset Findings

- Geolocation contains 261,831 exact duplicate rows.
- Orders contains 4,908 missing values.
- Products contains 2,448 missing values.
- Reviews contains 145,903 missing values.
- Review comment fields have substantial missingness.

Missing timestamps in Orders require investigation against order status.

Review comment fields are optional business attributes and should not automatically be treated as invalid records.

## 3. Synthetic Inventory Findings

- `Stockout_Flag` contains only zero values.
- `Order_Quantity` is zero in 94.49% of records.
- `Promotion_Flag` is zero in 89.84% of records.

The constant stockout target makes the current dataset unsuitable for meaningful stockout classification.

The business interpretation of zero-heavy order quantities requires further investigation.

## 4. Automotive Dataset Findings

Important constant columns include:

- `safety_stock`
- `max_inventory`
- `alpha_nxy`
- `transportation_size_s`
- `output_quantity_out_nxy`
- `planned_flow`

Some tables contain constant identifiers or parameters. These observations require business-context investigation before any removal or transformation.

Zero transportation sizes and zero safety stock values may limit the usefulness of downstream optimization models.

## 5. Store Item Demand Findings

- No missing values were identified.
- No exact duplicate rows were identified.
- Train and test tables do not contain constant columns.

The constant `sales` column in `sample_submission` is expected as a prediction template.

## 6. Technical Limitation

Date columns were stored as strings in the ingested Parquet tables.

Consequently, the initial assessment script did not calculate date minimum and maximum values.

Date parsing and temporal validation remain pending.

## 7. Engineering Decisions

No original dataset has been modified.

No missing values have been imputed.

No duplicate rows have been deleted.

No constant columns have been removed.

All findings are preserved as assessment evidence for subsequent data-cleaning decisions.

## 8. Current Status

DE-04: IN PROGRESS

Initial table-level and column-level assessments completed.

Pending:
- Date profiling.
- Business-context validation.
- Dataset-specific anomaly investigation.
- Final cleaning strategy.

## 9. Date Profiling Results

Date profiling was performed across 10 identified date columns.

| Metric | Result |
|---|---:|
| Date columns identified | 10 |
| Invalid date values | 0 |
| Failed files | 0 |

### Inventory Dataset

- Date range: 2024-01-01 to 2024-12-30.
- Total observations: 91,250.
- No invalid dates detected.
- 2024-12-31 is absent from the inspected dataset.

### Olist Dataset

- Order purchase dates range from September 2016 to October 2018.
- Delivery-related timestamps contain missing values.
- Estimated delivery dates extend to November 2018.
- Review answer timestamps extend to October 2018.
- No invalid date strings were detected.

### Store Item Demand Dataset

- Training period: 2013-01-01 to 2017-12-31.
- Test period: 2018-01-01 to 2018-03-31.
- Both tables contain valid, successfully parsed dates.

### Temporal Validation Limitations

Date parsing success does not establish chronological consistency.

The following checks remain necessary:

1. Purchase timestamp versus approval timestamp.
2. Approval timestamp versus carrier handover.
3. Carrier handover versus customer delivery.
4. Estimated delivery versus actual delivery.
5. Date continuity and missing periods in time-series datasets.

**Date Profiling Status: COMPLETED — INITIAL PARSING AND RANGE VALIDATION.**

## 11. Cross-Table Investigation — Canceled Order

A canceled order containing a customer delivery timestamp was investigated across three Olist tables.

### Orders Table

- Order status: canceled.
- Purchase timestamp: 2018-02-19.
- Carrier handover: 2018-02-20.
- Customer delivery timestamp: 2018-03-21.
- Estimated delivery date: 2018-03-09.

### Order Items Table

- One order-item record was found.
- Product price: 29.99.
- Freight value: 14.10.

### Payments Table

- Payment type: credit_card.
- Installments: 2.
- Payment value: 44.09.

### Key Observation

Product price plus freight value equals the recorded payment value:

29.99 + 14.10 = 44.09.

The order has associated item and payment records despite its canceled status and populated delivery timestamp.

### Engineering Interpretation

This is classified as a cross-table business anomaly requiring further investigation.

The available records do not independently establish whether the payment was settled, refunded, or whether the delivery was successfully completed.

No source records were modified or deleted.

## 12. Automotive Dataset — Detailed Anomaly Investigation

Nine selected columns were investigated using actual Parquet records.

### Results

| Table | Column | Records | Unique Values | Observed Value |
|---|---|---:|---:|---:|
| Products | transportation_size_s | 28,049 | 1 | 0 |
| Initial Inventories | safety_stock | 82 | 1 | 0 |
| Initial Inventories | max_inventory | 82 | 1 | 99,999 |
| Initial Inventories | period_t | 82 | 1 | 60 |
| Max Flow Group Per Arc | planned_flow | 20 | 1 | 2,000 |
| Operations | output_quantity_out_nxy | 15 | 1 | 1 |
| Operations | alpha_nxy | 15 | 1 | 0 |
| Demands | node_n | 28,000 | 1 | zp8 |
| Demands | demand_d_npt | 28,000 | 1 | 1 |

No missing values were identified in the nine investigated columns.

### Business Observations

1. Transportation size is zero for all product records.
2. Safety stock is zero across all initial inventory records.
3. Maximum inventory is consistently 99,999.
4. The group-level planned flow is consistently 2,000.
5. Operations output quantity is consistently 1.
6. Alpha parameter is zero across all operation records.
7. All demand records are associated with node `zp8`.
8. Demand quantity is consistently 1.

### Potential Downstream Implications

- Zero transportation size may limit transportation-capacity modelling.
- Zero safety stock prevents meaningful safety-stock variation in this dataset.
- Constant maximum inventory may act as a common upper bound.
- Unit demand values limit demand-volume variation.
- Constant node identifiers may reflect the scope of the individual table.

These are potential modelling limitations, not automatically confirmed data errors.

### Engineering Decision

All original values are retained.

No constant columns have been removed.

No zero values have been replaced.

Mathematical parameter meanings require confirmation from the original dataset documentation and model equations.

**Automotive Anomaly Investigation: COMPLETED — INITIAL VALUE DISTRIBUTION VALIDATED.**

## 13. Synthetic Inventory — Anomaly Investigation

Dataset dimensions: 91,250 rows × 15 columns.

### 13.1 Target Column Analysis

| Column | Unique Values | Zero Count | Zero Percentage |
|---|---:|---:|---:|
| Stockout_Flag | 1 | 91,250 | 100.00% |
| Order_Quantity | 301 | 86,223 | 94.49% |
| Promotion_Flag | 2 | 81,980 | 89.84% |

### 13.2 Date Analysis

| Metric | Result |
|---|---|
| Minimum Date | 2024-01-01 |
| Maximum Date | 2024-12-30 |
| Unique Dates | 365 |
| Invalid Dates | 0 |
| Missing Dates | 0 |

### 13.3 Entity Analysis

| Entity | Unique Values | Missing Values |
|---|---:|---:|
| SKU_ID | 50 | 0 |
| Warehouse_ID | 5 | 0 |
| Supplier_ID | 10 | 0 |
| Region | 4 | 0 |

### 13.4 Business Observations

1. Stockout_Flag is constant across all 91,250 records. It cannot support meaningful stockout classification in its current form.
2. Order_Quantity is zero in 94.49% of records. The business meaning of zero quantities requires further investigation.
3. Promotion_Flag has two unique values, with 89.84% zero values.
4. The dataset contains 50 SKUs, 5 warehouses, 10 suppliers and 4 regions.
5. No missing or invalid dates were identified.
6. The observed date range is 2024-01-01 to 2024-12-30.

### 13.5 Engineering Decisions

- Preserve the original Stockout_Flag values.
- Do not artificially introduce positive stockout labels.
- Investigate zero Order_Quantity before deciding on any transformation.
- Retain SKU_ID, Warehouse_ID, Supplier_ID and Region.
- Do not remove Promotion_Flag merely because its distribution is imbalanced.
- Preserve original records until the cleaning strategy is formally defined.

**Inventory Anomaly Investigation: COMPLETED — INITIAL FINDINGS VALIDATED.**

# 14. Final Data Quality Assessment

## 14.1 Overall Assessment

SCIO currently contains four source datasets:

1. Olist E-Commerce Dataset
2. Store Item Demand Dataset
3. Synthetic Inventory Dataset
4. Automotive Supply Chain Dataset

All 25 source tables/files were successfully ingested into Parquet format and passed source-to-Parquet round-trip validation.

Schema discovery successfully inspected 25 Parquet files and 126 columns.

Initial data-quality assessment, date profiling and dataset-specific anomaly investigations have been performed.

## 14.2 Dataset-wise Findings

### A. Olist E-Commerce Dataset

- Geolocation contains 261,831 exact duplicate rows from the initial dataset inspection.
- Several order timestamp inconsistencies were identified.
- Temporal investigation identified:
  - 1,359 carrier-before-approval violations.
  - 23 delivery-before-carrier violations.
  - 7,827 deliveries after estimated delivery dates.
- A canceled order with a delivery timestamp was identified and investigated across order items and payment records.

These findings require careful treatment rather than automatic deletion.

### B. Store Item Demand Dataset

- Training records: 913,000.
- Test records: 45,000.
- Sample submission records: 45,000.
- Training period: 2013-01-01 to 2017-12-31.
- Test period: 2018-01-01 to 2018-03-31.

The original train/test separation must be preserved. Test labels must not be introduced into training or model selection.

### C. Synthetic Inventory Dataset

- Records: 91,250.
- Columns: 15.
- Stockout_Flag is constant zero across all records.
- Order_Quantity is zero in 94.49% of records.
- Promotion_Flag is zero in 89.84% of records.
- Date coverage: 2024-01-01 to 2024-12-30.
- Unique dates: 365.
- Entity dimensions:
  - 50 SKUs.
  - 5 warehouses.
  - 10 suppliers.
  - 4 regions.

The constant stockout target cannot support meaningful stockout classification in its current form.

### D. Automotive Supply Chain Dataset

Nine selected columns were investigated in detail.

Important findings:

- transportation_size_s: 100% zero.
- safety_stock: 100% zero.
- max_inventory: constant at 99,999.
- planned_flow: constant at 2,000.
- demand quantity: constant at 1.
- alpha_nxy: 100% zero.
- All investigated columns had zero missing values.

These observations represent potential modelling limitations. They are not automatically confirmed data errors.

## 14.3 Cleaning Strategy

| Finding | Planned Engineering Action |
|---|---|
| Exact duplicate geolocation rows | Investigate and define deduplication rules |
| Olist temporal violations | Preserve records and classify anomalies |
| Constant Stockout_Flag | Retain original target; document dataset limitation |
| Zero-heavy Order_Quantity | Investigate business meaning before transformation |
| Zero transportation size | Preserve original values; investigate source semantics |
| Zero safety stock | Preserve original values; document limitation |
| Constant columns | Evaluate table context and downstream business use before removal |
| Missing values | Apply column-specific treatment based on business meaning |
| Store Item Demand test data | Preserve train/test separation |
| Automotive parameter limitations | Consult original model documentation before modifying values |

## 14.4 Data Engineering Principles

The following rules will govern the cleaning phase:

1. Never modify raw source data.
2. Preserve reproducibility of every transformation.
3. Never replace missing values without a documented reason.
4. Never delete records solely because they appear unusual.
5. Never introduce synthetic target labels to improve model performance.
6. Maintain train/test separation.
7. Record all cleaning operations and their impact.
8. Preserve original identifiers and business relationships.
9. Validate cleaned outputs against documented rules.

## 14.5 Final Status

| Activity | Status |
|---|---|
| Data collection inventory | COMPLETED |
| Data ingestion and Parquet persistence | VALIDATED |
| Source-to-Parquet validation | VALIDATED |
| Schema discovery | VALIDATED |
| Initial data-quality assessment | VALIDATED |
| Date profiling | VALIDATED |
| Olist temporal investigation | COMPLETED |
| Automotive anomaly investigation | VALIDATED |
| Inventory anomaly investigation | VALIDATED |
| Final findings consolidation | COMPLETED |

**DE-04: FINAL DATA QUALITY ASSESSMENT — DOCUMENTATION COMPLETED.**

The next phase is DE-05 — Data Cleaning & Standardization.

No source data has been modified during the assessment phase.