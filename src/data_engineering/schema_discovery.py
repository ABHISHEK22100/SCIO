from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
REPORT_DIR = PROJECT_ROOT / "reports"


def inspect_table(file_path):
    """Inspect the schema and basic column statistics."""

    relative_path = file_path.relative_to(INTERIM_DIR)

    dataset = relative_path.parts[0]
    table_name = file_path.stem

    df = pd.read_parquet(file_path)

    rows, columns = df.shape
    records = []

    for column in df.columns:

        series = df[column]

        null_count = int(series.isna().sum())
        unique_count = int(series.nunique(dropna=True))

        records.append({
            "dataset": dataset,
            "table": table_name,
            "column": column,
            "data_type": str(series.dtype),
            "total_rows": rows,
            "null_count": null_count,
            "null_percentage": round(
                (null_count / rows) * 100, 2
            ) if rows else 0,
            "unique_count": unique_count,
        })

    return records


def run_schema_discovery():

    parquet_files = sorted(INTERIM_DIR.rglob("*.parquet"))

    all_records = []
    failed_files = []

    for file_path in parquet_files:

        try:
            records = inspect_table(file_path)
            all_records.extend(records)

            print(
                f"{file_path.relative_to(INTERIM_DIR)}: SUCCESS"
            )

        except Exception as error:

            failed_files.append({
                "file": str(file_path),
                "error": str(error),
            })

            print(f"{file_path.name}: FAILED - {error}")

    return all_records, failed_files


def main():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    records, failed_files = run_schema_discovery()

    schema_df = pd.DataFrame(records)

    report_path = REPORT_DIR / "schema_discovery_report.csv"

    schema_df.to_csv(report_path, index=False)

    print("\nSCIO - Schema Discovery Summary\n")

    print(f"Total Parquet files: {len(list(INTERIM_DIR.rglob('*.parquet')))}")
    print(f"Total columns inspected: {len(schema_df)}")
    print(f"Failed files: {len(failed_files)}")

    print(f"\nReport saved: {report_path}")


if __name__ == "__main__":
    main()