# SCIO — Data Cleaning & Standardization Strategy

## 1. Objective

The objective of this phase is to transform ingested datasets into clean, standardized, validated and reusable datasets while preserving original source data.

## 2. Data Architecture

- Raw: Original source datasets.
- Interim: Ingested and persisted Parquet datasets.
- Processed: Cleaned and standardized datasets.

Raw and interim datasets must remain unchanged during cleaning.

## 3. Dataset-wise Strategy

### Olist
- Investigate and remove verified exact duplicate geolocation records.
- Apply column-specific missing-value treatment.
- Preserve optional review comments.
- Investigate temporal inconsistencies.
- Standardize appropriate data types.

### Store Item Demand
- Preserve train/test separation.
- Standardize date and identifier types.
- Preserve potential demand outliers.
- Avoid unnecessary transformations.

### Synthetic Inventory
- Preserve constant Stockout_Flag values.
- Investigate zero-heavy Order_Quantity.
- Preserve Promotion_Flag.
- Standardize dates and entity identifiers.
- Clearly identify the dataset as synthetic.

### Automotive Supply Chain
- Standardize product identifiers across worksheets.
- Preserve original mathematical parameters.
- Investigate planning-period inconsistencies.
- Retain constant columns unless a justified transformation is established.

## 4. Engineering Principles

1. Never modify raw source data.
2. Never overwrite interim datasets.
3. Document every transformation.
4. Avoid unsupported assumptions.
5. Preserve business identifiers.
6. Prevent train/test leakage.
7. Validate record counts and data types.
8. Maintain reproducibility.
9. Generate cleaning reports.
10. Accept processed datasets only after validation.

## 5. Output Architecture

Cleaned datasets will be stored under:

`data/processed/`

Cleaning reports will be stored under:

`reports/`

Reusable transformations will eventually be maintained under:

`src/data_engineering/`

## 6. Validation Criteria

- Expected schema is preserved.
- No unintended records are removed.
- Duplicate treatment follows documented rules.
- Missing-value treatment is justified.
- Data types are standardized.
- Original datasets remain unchanged.
- Processed datasets pass validation.

## 7. Current Status

DE-05.01 — IN PROGRESS

Cleaning strategy defined. Implementation and validation pending.

## 8. Olist Orders — Missing Timestamp Investigation

### Findings

The Orders dataset contains missing values in three timestamp columns:

| Column | Missing Values |
|---|---:|
| order_approved_at | 160 |
| order_delivered_carrier_date | 1,783 |
| order_delivered_customer_date | 2,965 |

### Investigation Findings

- 14 delivered orders have missing approval timestamps.
- 2 delivered orders have missing carrier timestamps.
- 8 delivered orders have missing customer delivery timestamps.
- There are 23 unique delivered orders affected by at least one missing timestamp.
- 12 affected delivered orders were purchased between 17 and 19 February 2017.
- All 12 February records have missing approval timestamps, while their carrier and customer delivery timestamps are available.

### Date-Window Investigation

For orders purchased between 17 and 19 February 2017:

| Order Status | Total Orders | Missing Approval |
|---|---:|---:|
| delivered | 134 | 12 |
| processing | 3 | 0 |
| unavailable | 3 | 0 |
| Total | 140 | 12 |

Combined timestamp investigation:

| Order Status | Missing Approval | Missing Carrier | Missing Customer Delivery |
|---|---:|---:|---:|
| delivered | 12 | 0 | 0 |
| processing | 0 | 3 | 3 |
| unavailable | 0 | 3 | 3 |

### Treatment Decision

All missing timestamp values will be preserved as NaN.

No artificial timestamps will be generated, and no orders will be deleted solely because of these missing values.

### Rationale

Missing timestamps may represent incomplete event recording or valid order lifecycle states. The available dataset does not establish the root cause of every missing timestamp.

### Status

Investigation completed. Treatment rules defined. Implementation and validation pending.

## 9. Olist Products — Missing Value Investigation

### Dataset Profile

- Total records: 32,951
- Total columns: 9
- Total missing values: 2,448
- Unique affected products: 611

### Missing Value Distribution

| Column | Missing Values | Missing Percentage |
|---|---:|---:|
| product_category_name | 610 | 1.85% |
| product_name_lenght | 610 | 1.85% |
| product_description_lenght | 610 | 1.85% |
| product_photos_qty | 610 | 1.85% |
| product_weight_g | 2 | 0.01% |
| product_length_cm | 2 | 0.01% |
| product_height_cm | 2 | 0.01% |
| product_width_cm | 2 | 0.01% |

### Missing Value Overlap

- 610 products have all four metadata attributes missing.
- 2 products have all four physical attributes missing.
- 1 product belongs to both groups.
- 609 products have only metadata missing.
- 1 product has only physical attributes missing.
- 1 product has both groups missing.
- Total unique affected products: 611.

### Transaction Usage Investigation

The 611 affected product IDs were compared against the Olist order_items table.

| Metric | Result |
|---|---:|
| Affected products | 611 |
| Used in orders | 611 |
| Not used in orders | 0 |
| Usage percentage | 100% |

All affected product IDs were found in order transactions.

### Treatment Decision

- Preserve all original product records.
- Preserve missing metadata as NaN.
- Preserve missing physical attributes as NaN.
- Do not invent product categories or descriptions.
- Do not impute weight or dimensions without reliable evidence.
- Do not delete products based on missing attributes.

### Business Implications

Missing metadata can affect product categorization and product-level analytics.

Missing physical attributes can affect logistics and shipping analysis.

The actual downstream impact depends on the analytical use case.

### Status

Investigation completed. Treatment rules defined. Transformation and validation pending.

## 10. Olist Reviews — Missing Value Investigation

### Dataset Profile

- Total records: 99,224
- Total columns: 7
- Missing values in review_comment_title: 87,656 (88.34%)
- Missing values in review_comment_message: 58,247 (58.70%)
- Total missing cells: 145,903

### Comment Availability Patterns

| Comment Pattern | Review Count |
|---|---:|
| Both Missing | 56,518 |
| Only Title Missing | 31,138 |
| Only Message Missing | 1,729 |
| Both Available | 9,839 |
| Total | 99,224 |

Pattern validation confirmed that all four mutually exclusive categories account for the complete dataset.

### Review Score Analysis

The relationship between review scores and comment availability was investigated.

| Review Score | Both Missing (%) | Both Available (%) |
|---|---:|---:|
| 1 | 22.72 | 15.66 |
| 2 | 31.29 | 14.54 |
| 3 | 55.45 | 9.01 |
| 4 | 67.20 | 7.49 |
| 5 | 61.99 | 9.46 |

### Business Observation

Lower review scores show a comparatively higher proportion of written feedback availability.

Higher review scores show a comparatively higher proportion of reviews with both comment fields missing.

This is a descriptive association and does not establish causation.

### Treatment Decision

- Preserve missing review_comment_title values as NaN.
- Preserve missing review_comment_message values as NaN.
- Retain all review records.
- Do not generate artificial comments.
- Preserve original review scores.

### Status

Missing-value investigation completed. Comment-pattern validation passed. Treatment rules defined. Transformation and final validation pending.


# 05 — DATA CLEANING & STANDARDIZATION

## 1. Objective

The objective of DE-05 was to resolve validated data quality issues, standardize important data types and representations, and persist cleaned datasets in the processed data layer.

Original raw and interim datasets were preserved. Cleaning decisions were based on business relevance rather than applying transformations indiscriminately.

The primary goals were:

- Resolve verified duplicate records.
- Standardize important date and numeric data types.
- Clean inconsistent text representations where justified.
- Preserve meaningful missing values.
- Avoid unsupported data imputation and record deletion.
- Persist cleaned datasets in Parquet format.
- Validate the processed data layer.

---

## 2. Dataset-wise Cleaning Summary

### 2.1 Olist E-Commerce Dataset

#### Geolocation

- Removed 261,831 original exact duplicate rows.
- Standardized verified São Paulo city-name variants for state SP.
- Removed 7,852 additional exact duplicates created by city-name normalization.
- Final processed records: 730,480.
- Final exact duplicates: 0.
- Missing values: 0.
- Original columns preserved.
- Final processed dataset was reloaded and validated successfully.

#### Orders

- Standardized five timestamp columns to datetime.
- Preserved missing timestamps.
- Preserved all order records.
- No missing-value imputation or record deletion was performed.
- Temporal inconsistencies identified during data quality assessment were documented:
  - 1,359 carrier timestamps preceded approval timestamps.
  - 23 delivery timestamps preceded carrier timestamps.
  - 7,827 deliveries occurred after their estimated delivery dates.

These records were preserved because the inconsistencies require business-level interpretation rather than automatic correction.

#### Products

- Standardized seven numeric attributes to nullable integer types.
- Preserved missing physical and descriptive attributes.
- Retained zero product weights rather than inferring replacement values.
- Identified four products with zero weight as potential anomalies.
- No product records were deleted.
- Missing values were not artificially imputed.

#### Reviews

- Removed leading and trailing whitespace from review title and message fields.
- Preserved missing comments and original review records.
- No artificial comments were generated.
- Original review content was preserved apart from whitespace standardization.

#### Remaining Olist Tables

The following tables were persisted without unnecessary transformations:

- Category Translation
- Customers
- Order Items
- Payments
- Sellers

Original records and column structures were preserved.

---

### 2.2 Store Item Demand Dataset

- Standardized train and test date columns to datetime.
- Preserved the original temporal train/test separation.
- Training records: 913,000.
- Test records: 45,000.
- No missing dates were identified.
- All 500 store-item combinations were preserved.
- Sample submission was intentionally excluded from processed analytical data because it is a submission template, not actual training data.

---

### 2.3 Synthetic Inventory Dataset

- Standardized the Date column to datetime.
- Preserved all 91,250 records.
- Retained original numeric values and business identifiers.
- No unnecessary imputation or record deletion was performed.
- Preserved the constant Stockout_Flag.
- Stockout_Flag is not suitable as a predictive classification target in its current form because all values are zero.
- Existing zero values in order quantity and demand forecast were preserved.

---

### 2.4 Automotive Supply Chain Dataset

- Persisted all 12 source tables into the processed layer.
- No unsupported transformations were applied.
- Original identifiers, planning periods and numeric parameters were preserved.
- Constant and zero-valued parameters were retained because their business meaning requires domain-level interpretation.
- All 12 processed tables passed persistence validation.

---

## 3. Processed Data Storage

All required analytical datasets were persisted in Parquet format.

| Dataset | Processed Files |
|---|---:|
| Olist | 9 |
| Store Item Demand | 2 |
| Inventory | 1 |
| Automotive | 12 |
| **Total** | **24** |

The Store Item Demand sample submission template was intentionally excluded.

Processed data was stored in the following directory structure:

```text
data/
├── interim/
│   ├── olist/
│   ├── store_item_demand/
│   ├── inventory/
│   └── automotive/
│
└── processed/
    ├── olist/
    ├── store_item_demand/
    ├── inventory/
    └── automotive/
```

Original interim datasets were retained to maintain data traceability and reproducibility.

---

## 4. Persistence Validation

All 24 processed Parquet files were checked through dataset-specific validation.

Validation included:

- File coverage between interim and processed layers.
- Row counts and column names for datasets without intentional row changes.
- Dataset-specific cleaning checks for Geolocation.
- Exact DataFrame comparison for Automotive persistence.
- Reloading processed Parquet files to verify saved outputs.

Geolocation was validated separately because intentional duplicate removal changed its row count.

Final validation results:

| Validation Metric | Result |
|---|---:|
| Total processed files | 24 |
| Successfully validated | 24 |
| Failed files | 0 |
| Final validation status | PASSED |

**DE-05 Final Validation: PASSED**

---

## 5. Important Data Limitations

The following limitations were identified and documented for subsequent analytical and modelling phases:

1. Missing Olist review comments were preserved because they are optional attributes.
2. Missing product attributes were preserved rather than artificially imputed.
3. Zero product weights remain potential anomalies requiring source-level verification.
4. Inventory Stockout_Flag is constant zero and cannot support meaningful classification in its current form.
5. Automotive constant and zero-valued parameters require domain interpretation before modelling.
6. Store Item Demand sample submission values are placeholders and are not actual sales observations.
7. Olist temporal inconsistencies were preserved for further business-level investigation.

These limitations will be considered during feature engineering, model development and optimization.

---

## 6. Engineering Principles Followed

The following engineering principles were maintained throughout the cleaning process:

- Raw and interim source data were preserved.
- No unjustified record deletion was performed.
- Missing values were not automatically imputed.
- Original identifiers and business relationships were retained.
- Train/test temporal separation was preserved.
- Transformations were applied only when justified.
- Processed outputs were persisted in Parquet format.
- Dataset-specific validation rules were applied.
- Known data limitations were documented.
- Reproducibility and data traceability were maintained.

---

## 7. Final Status

| Activity | Status |
|---|---|
| Geolocation cleaning and validation | COMPLETED |
| Orders timestamp standardization | COMPLETED |
| Products numeric standardization | COMPLETED |
| Reviews whitespace standardization | COMPLETED |
| Store Item Demand date standardization | COMPLETED |
| Inventory date standardization | COMPLETED |
| Automotive persistence | COMPLETED |
| Automotive persistence validation | VALIDATED |
| Remaining Olist table persistence | COMPLETED |
| Processed data persistence | COMPLETED |
| Final processed data validation | PASSED |
| Final documentation review | COMPLETED |

### DE-05: DATA CLEANING & STANDARDIZATION — COMPLETED

All 24 required processed Parquet files have been persisted and successfully validated.

The processed data layer is now ready for the next phase of SCIO development, subject to the documented dataset limitations and future business-level requirements.