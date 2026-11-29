from pathlib import Path
import re
import pandas as pd
from pandas.testing import assert_frame_equal


PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "reports"

INGESTION_REPORT = REPORT_DIR / "data_ingestion_report.csv"
VALIDATION_REPORT = REPORT_DIR / "data_validation_report.csv"

AUTOMOTIVE_FILE = (
    RAW_DATA_DIR
    / "automotive"
    / "2020_dataset_OfAutomotiveProductionNetwork.xlsb"
)


def get_source_data(dataset, filename):
    """Read the original source data."""

    if dataset == "automotive":
        return pd.read_excel(
            AUTOMOTIVE_FILE,
            sheet_name=filename,
            engine="pyxlsb"
        )

    if dataset == "olist":
        source_path = RAW_DATA_DIR / filename

    else:
        source_path = RAW_DATA_DIR / dataset / filename

    return pd.read_csv(source_path)


def validate_record(record):
    """Compare original source data with persisted Parquet data."""

    dataset = record["dataset"]
    filename = record["file"]
    parquet_path = PROJECT_ROOT / record["parquet_path"]

    try:
        source_df = get_source_data(dataset, filename)
        parquet_df = pd.read_parquet(parquet_path)

        assert_frame_equal(
            source_df,
            parquet_df,
            check_dtype=True
        )

        return {
            "dataset": dataset,
            "file": filename,
            "validation_status": "VALIDATED",
            "source_rows": len(source_df),
            "parquet_rows": len(parquet_df),
            "source_columns": len(source_df.columns),
            "parquet_columns": len(parquet_df.columns),
            "error": None,
        }

    except Exception as error:

        return {
            "dataset": dataset,
            "file": filename,
            "validation_status": "FAILED",
            "source_rows": None,
            "parquet_rows": None,
            "source_columns": None,
            "parquet_columns": None,
            "error": str(error),
        }


def main():

    if not INGESTION_REPORT.is_file():
        raise FileNotFoundError(
            f"Ingestion report not found: {INGESTION_REPORT}"
        )

    ingestion_df = pd.read_csv(INGESTION_REPORT)

    successful_records = ingestion_df[
        (ingestion_df["ingestion_status"] == "SUCCESS")
        & (ingestion_df["persistence_status"] == "SUCCESS")
    ]

    results = []

    for _, record in successful_records.iterrows():

        result = validate_record(record)
        results.append(result)

        print(
            f"{result['dataset']}/{result['file']}: "
            f"{result['validation_status']}"
        )

    validation_df = pd.DataFrame(results)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    validation_df.to_csv(
        VALIDATION_REPORT,
        index=False
    )

    validated = (
        validation_df["validation_status"] == "VALIDATED"
    ).sum()

    failed = (
        validation_df["validation_status"] == "FAILED"
    ).sum()

    print("\nSCIO - Data Validation Summary")
    print(f"Total checked: {len(validation_df)}")
    print(f"Validated: {validated}")
    print(f"Failed: {failed}")
    print(f"Report saved: {VALIDATION_REPORT}")


if __name__ == "__main__":
    main()