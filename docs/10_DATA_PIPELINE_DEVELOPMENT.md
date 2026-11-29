# DE-10: Data Pipeline Development

## 1. Objective

The objective of this phase is to develop a modular, reusable, configurable and reproducible data pipeline for SCIO.

The pipeline automates the Olist Order Item transformation workflow and provides logging, exception handling, output validation and execution reporting.

## 2. Pipeline Architecture

The implemented pipeline follows this workflow:

Input Parquet Dataset
↓
Configuration Loading (YAML)
↓
Input Data Loading
↓
Data Transformation
↓
Output Validation
↓
Processed Parquet Storage
↓
Execution Report Generation

## 3. Input Dataset

**Source File:**
`data/processed/olist/order_item_base.parquet`

The input dataset contains:

- Rows: 112,650
- Columns: 38
- Format: Parquet

## 4. Transformation Operations

The pipeline uses the reusable transformation function:

`transform_olist_order_items()`

The following operations are performed:

1. Datetime standardization.
2. Nullable integer conversion.
3. Seller column standardization.
4. Delivery time calculation.
5. Delivery delay calculation.
6. Late delivery classification.

### Generated Business Features

| Feature | Description |
|---|---|
| delivery_time_days | Actual delivery duration in days |
| delivery_delay_days | Difference between actual and estimated delivery dates |
| is_late_delivery | Indicates whether an order was delivered late |

## 5. Configuration Management

Pipeline configuration is maintained separately in:

`configs/pipeline.yaml`

The configuration manages:

- Pipeline name and description.
- Input and output file paths.
- Execution report path.
- Log file path.
- Output overwrite settings.
- Row-count validation.
- Output column validation.
- Logging level and format.

This separation makes the pipeline easier to configure and maintain.

## 6. Logging and Exception Handling

Python logging is implemented to record pipeline execution activities.

The pipeline records:

- Pipeline execution start.
- Input dataset loading.
- Input row count.
- Transformation execution.
- Output validation.
- Output file creation.
- Execution report generation.

Exception handling is implemented to identify and report execution failures.

Log file:

`reports/pipeline.log`

## 7. Output Dataset

**Output File:**

`data/processed/olist/pipeline/order_item_configured_output.parquet`

Verified output:

- Rows: 112,650
- Columns: 41
- Format: Parquet

The original input dataset remains unchanged.

## 8. Output Validation

The pipeline performs output validation.

The following checks were successfully completed:

- Output file existence.
- Input and output row-count consistency.
- Expected output feature availability.
- Successful output generation.

### Validation Results

| Validation | Result |
|---|---|
| Input rows | 112,650 |
| Output rows | 112,650 |
| Input columns | 38 |
| Output columns | 41 |
| Required business features | Present |
| Row-count validation | PASS |
| Output validation | PASS |

## 9. Automated Testing

Pytest was used to test the pipeline, cleaning functions and transformation functions.

### Test Results

| Test Module | Tests Passed |
|---|---:|
| test_cleaning.py | 7 |
| test_pipeline.py | 5 |
| test_transformation.py | 14 |
| **Total** | **26** |

**Final Test Result: 26 passed**

Execution time: 7.39 seconds.

No test failures were reported in the complete test suite.

## 10. Execution Command

The pipeline can be executed from the SCIO project root using:

```powershell
& "F:\Anaconda3\envs\scio\python.exe" src/data_engineering/pipeline.py
```

The pipeline uses the configuration defined in `configs/pipeline.yaml`.

## 11. Generated Artifacts

| Artifact | Location |
|---|---|
| Pipeline implementation | `src/data_engineering/pipeline.py` |
| Pipeline configuration | `configs/pipeline.yaml` |
| Transformed dataset | `data/processed/olist/pipeline/` |
| Execution report | `reports/pipeline_execution_report.json` |
| Log file | `reports/pipeline.log` |
| Pipeline tests | `tests/test_pipeline.py` |

## 12. Scope and Limitations

The current implementation automates the Olist Order Item transformation workflow using an already integrated and processed dataset.

Raw data ingestion, PostgreSQL loading and other dataset workflows remain separate modules and are not automatically executed by this pipeline.

This separation prevents unnecessary data reprocessing and uncontrolled database reloads.

## 13. Conclusion

The SCIO data pipeline has been implemented with modular transformation logic, YAML-based configuration management, logging, exception handling, output validation and automated testing.

The pipeline successfully transformed 112,650 input records into 112,650 output records.

The complete automated test suite reported 26 passing tests.

**DE-10: Data Pipeline Development — Implementation and initial verification completed.**
