from pathlib import Path
import pandas as pd
import json


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
REPORT_DIR = PROJECT_ROOT / "reports"


# ==========================================
# 2. TABLE-LEVEL QUALITY ASSESSMENT
# ==========================================

def assess_table_quality(file_path):

    df = pd.read_parquet(file_path)

    rows, columns = df.shape

    total_cells = rows * columns

    missing_values = int(df.isna().sum().sum())

    duplicate_rows = int(df.duplicated().sum())

    constant_columns = [
        column
        for column in df.columns
        if df[column].nunique(dropna=False) <= 1
    ]

    result = {
        "dataset": file_path.parent.name,
        "table": file_path.stem,
        "total_rows": rows,
        "total_columns": columns,
        "missing_values": missing_values,
        "missing_percentage": round(
            missing_values / total_cells * 100, 2
        ) if total_cells else 0,
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": round(
            duplicate_rows / rows * 100, 2
        ) if rows else 0,
        "constant_columns": ", ".join(constant_columns)
    }

    return result


# ==========================================
# 3. COLUMN-LEVEL QUALITY ASSESSMENT
# ==========================================

def assess_column_quality(file_path):

    df = pd.read_parquet(file_path)

    records = []

    for column in df.columns:

        series = df[column]

        rows = len(df)

        null_count = int(series.isna().sum())

        unique_count = int(series.nunique(dropna=True))

        record = {
            "dataset": file_path.parent.name,
            "table": file_path.stem,
            "column": column,
            "data_type": str(series.dtype),
            "total_rows": rows,
            "null_count": null_count,
            "null_percentage": round(
                null_count / rows * 100, 2
            ) if rows else 0,
            "unique_count": unique_count
        }

        # Numerical columns
        if pd.api.types.is_numeric_dtype(series):

            record["zero_count"] = int((series == 0).sum())

            record["zero_percentage"] = round(
                (series == 0).sum() / rows * 100, 2
            ) if rows else 0

            record["minimum"] = series.min()

            record["maximum"] = series.max()

        else:

            record["zero_count"] = None
            record["zero_percentage"] = None
            record["minimum"] = None
            record["maximum"] = None

        # Date columns
        if pd.api.types.is_datetime64_any_dtype(series):

            record["date_minimum"] = series.min()

            record["date_maximum"] = series.max()

        else:

            record["date_minimum"] = None
            record["date_maximum"] = None

        records.append(record)

    return records


# ==========================================
# 4. RUN QUALITY ASSESSMENT
# ==========================================

def run_quality_assessment():

    parquet_files = sorted(
        INTERIM_DIR.rglob("*.parquet")
    )

    table_records = []

    column_records = []

    failed_files = []

    for file_path in parquet_files:

        try:

            table_result = assess_table_quality(file_path)

            column_result = assess_column_quality(file_path)

            table_records.append(table_result)

            column_records.extend(column_result)

            print(
                f"{file_path.relative_to(INTERIM_DIR)} : SUCCESS"
            )

        except Exception as error:

            failed_files.append({
                "file": str(file_path),
                "error": str(error)
            })

            print(
                f"{file_path.name} : FAILED - {error}"
            )

    return table_records, column_records, failed_files


# ==========================================
# 5. SAVE QUALITY REPORTS
# ==========================================

def main():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    table_records, column_records, failed_files = (
        run_quality_assessment()
    )

    table_df = pd.DataFrame(table_records)

    column_df = pd.DataFrame(column_records)

    table_report = (
        REPORT_DIR / "data_quality_table_report.csv"
    )

    column_report = (
        REPORT_DIR / "data_quality_column_report.csv"
    )

    table_df.to_csv(table_report, index=False)

    column_df.to_csv(column_report, index=False)

    summary = {
        "total_files": len(table_records) + len(failed_files),
        "successful_files": len(table_records),
        "failed_files": len(failed_files),
        "total_tables": len(table_records),
        "total_columns": len(column_records)
    }

    summary_path = (
        REPORT_DIR / "data_quality_summary.json"
    )

    with open(summary_path, "w", encoding="utf-8") as file:

        json.dump(summary, file, indent=4)

    print("\nSCIO - DATA QUALITY ASSESSMENT")
    print("-" * 45)

    print(f"Total files: {summary['total_files']}")
    print(f"Successful files: {summary['successful_files']}")
    print(f"Failed files: {summary['failed_files']}")
    print(f"Total columns: {summary['total_columns']}")

    print("\nReports generated successfully!")


if __name__ == "__main__":
    main()