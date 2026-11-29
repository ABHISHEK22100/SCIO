# SCIO — Data Collection

## 1. Objective

The objective of this phase is to discover the source dataset files, extract basic file metadata, verify expected file availability, and generate collection audit reports.

## 2. Dataset Sources

| Dataset | Expected Files | Discovered Files |
|---|---:|---:|
| Olist | 9 | 9 |
| Store Item Demand | 3 | 3 |
| Inventory | 1 | 1 |
| Automotive | 1 | 1 |
| **Total** | **14** | **14** |

## 3. Implementation

Implemented the initial data collection module:

`src/data_engineering/data_collection.py`

The module performs:

- Dataset directory discovery.
- File discovery.
- File metadata extraction.
- Expected filename validation.
- Empty-file detection based on file size.
- CSV and JSON report generation.

## 4. Metadata Collected

The following attributes are recorded:

- Dataset name
- File name
- Relative file path
- File extension
- File size in bytes
- File size in KB
- Empty-file indicator

## 5. Generated Reports

| Report | Location | Purpose |
|---|---|---|
| Data Inventory | `reports/data_collection_inventory.csv` | File-level metadata |
| Collection Summary | `reports/data_collection_summary.json` | Dataset-level collection status |

## 6. Validation Results

All 14 expected files were discovered successfully.

| Dataset | Validation Status |
|---|---|
| Olist | EXPECTED_FILES_PRESENT |
| Store Item Demand | EXPECTED_FILES_PRESENT |
| Inventory | EXPECTED_FILES_PRESENT |
| Automotive | EXPECTED_FILES_PRESENT |

No zero-byte files were detected during the collection audit.

## 7. Limitations

This phase validates file discovery, expected filenames, and file sizes only.

It does not establish:

- Whether files contain valid business records.
- Whether CSV or XLSB files are structurally valid.
- Whether schemas are correct.
- Whether records contain missing or invalid values.
- Whether datasets are suitable for integration.

These checks belong to subsequent data engineering activities.

## 8. Current Status

**DE-01 — Initial Data Collection: COMPLETED**

File discovery, metadata extraction, expected filename validation, and report generation were executed successfully.

Final data-content validation remains pending in subsequent phases.