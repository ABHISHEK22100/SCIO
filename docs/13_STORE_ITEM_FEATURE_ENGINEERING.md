# SCIO — Store Item Demand Feature Engineering

## 1. Overview

This document describes the feature engineering and preprocessing workflow implemented for the Store Item Demand dataset in the SCIO project.

**Objective:** Prepare historical store-item sales data for machine learning-based demand forecasting.

### Dataset Information

| Property | Value |
|---|---:|
| Training records | 913,000 |
| Test records | 45,000 |
| Unique stores | 10 |
| Unique items | 50 |
| Store-item combinations | 500 |
| Training period | 2013-01-01 to 2017-12-31 |
| Test period | 2018-01-01 to 2018-03-31 |
| Forecast horizon | 90 days |

## 2. Calendar Feature Engineering

Seven calendar features were generated.

| Feature | Description |
|---|---|
| year | Calendar year |
| month | Month number |
| day | Day of month |
| day_of_week | Day of week |
| day_of_year | Day number within year |
| week_of_year | ISO week number |
| is_weekend | Weekend indicator |

All seven features were successfully generated for training and test datasets.

## 3. Lag Feature Engineering

Lag features capture historical demand patterns.

| Feature | Description |
|---|---|
| lag_1 | Previous day's sales |
| lag_7 | Sales seven days earlier |
| lag_14 | Sales fourteen days earlier |
| lag_28 | Sales twenty-eight days earlier |

Features were generated independently for each store-item combination using groupby and shift operations.

## 4. Rolling Statistics

Three rolling statistical features were created.

| Feature | Description |
|---|---|
| rolling_mean_7 | Previous seven days' average sales |
| rolling_mean_30 | Previous thirty days' average sales |
| rolling_std_7 | Previous seven days' sales standard deviation |

A one-period shift was applied before rolling calculations to prevent current-day target leakage.

## 5. Feature Engineering Pipeline

A reusable function named `build_store_item_features()` was implemented.

Its responsibilities:

1. Chronological sorting.
2. Calendar feature generation.
3. Lag feature generation.
4. Rolling statistical feature generation.
5. Returning the engineered dataset.

Pipeline reproducibility was validated by comparing manually generated features with pipeline-generated features.

**Result:** Both datasets contained identical values and columns.

## 6. Feature Validation

| Validation | Result |
|---|---|
| Duplicate date-store-item records | 0 |
| Infinite values | 0 |
| Calendar feature missing values | 0 |
| Lag leakage validation | Passed |
| Rolling leakage validation | Passed |
| Train-test calendar schema alignment | Passed |
| Pipeline reproducibility | Passed |

### Expected Missing Values

Initial observations in each store-item series do not have sufficient historical information.

| Feature | Missing Values |
|---|---:|
| lag_1 | 500 |
| lag_7 | 3,500 |
| lag_14 | 7,000 |
| lag_28 | 14,000 |
| rolling_mean_7 | 3,500 |
| rolling_mean_30 | 15,000 |
| rolling_std_7 | 3,500 |

These missing values are expected consequences of historical window requirements.

## 7. Feature Completeness

Rows with incomplete lag or rolling features were excluded from the modelling candidate.

| Property | Value |
|---|---:|
| Original records | 913,000 |
| Complete records | 898,000 |
| Incomplete records | 15,000 |
| Complete percentage | 98.36% |

The original engineered dataset was preserved.

## 8. Correlation Analysis

Selected correlations with the target variable `sales`:

| Feature | Correlation |
|---|---:|
| lag_7 | 0.929009 |
| rolling_mean_7 | 0.925682 |
| lag_14 | 0.921227 |
| rolling_mean_30 | 0.919438 |
| lag_28 | 0.905221 |
| lag_1 | 0.878715 |
| rolling_std_7 | 0.762671 |
| day_of_week | 0.222608 |
| year | 0.182360 |
| is_weekend | 0.179098 |
| month | 0.087414 |

Historical sales features demonstrated strong linear associations with current sales.

Highly correlated features were retained for future model-based evaluation rather than automatically removed.

## 9. Initial Chronological Split

An initial chronological split was created.

| Dataset | Period | Records |
|---|---|---:|
| Training | 2013–2016 | 715,500 |
| Validation | 2017 | 182,500 |

Important limitation:

This is an initial chronological split, not the final recursive forecasting evaluation.

The validation features were generated using actual historical sales throughout 2017. Therefore, they cannot directly represent a 90-day recursive forecasting simulation.

Recursive validation will be implemented during model development.

## 10. Saved Feature Artifacts

Feature datasets were saved in Parquet format.

Directory:

`data/processed/store_item_demand/features/`

| Artifact | Shape | Purpose |
|---|---|---|
| train_features.parquet | 913,000 × 18 | Full engineered training dataset, including expected historical warm-up NaN values |
| train_model.parquet | 898,000 × 18 | Feature-complete modelling candidate |
| test_features.parquet | 45,000 × 11 | Test data with calendar features |

All three artifacts were reloaded and verified.

Data integrity checks passed after correcting the modelling dataset index.

## 11. Known Limitations and Future Work

1. Recursive forecasting feature generation is pending.
2. Final chronological forecasting validation is pending.
3. Model-based feature importance analysis is pending.
4. Final feature selection is pending.
5. Test inference pipeline is pending.
6. Model performance evaluation is pending.

The test dataset currently contains calendar features only. Future lag and rolling features will be generated using historical actual sales and previously generated predictions.

### Feature Availability During Forecasting

- Calendar features are known in advance and can be generated for future dates.
- Lag and rolling features require historical sales observations.
- During recursive forecasting, actual future sales are unavailable.
- Therefore, future lag and rolling features must be updated using previously generated model predictions.
- This approach will be validated during the machine learning development phase.

## 12. Conclusion

The Store Item Demand dataset now has a reusable feature engineering pipeline with calendar, lag and rolling statistical features.

Feature validation, leakage checks, schema alignment and artifact persistence have been completed.

The dataset is prepared for the next stage: machine learning model development and realistic multi-step demand forecasting.