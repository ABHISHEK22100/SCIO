from pathlib import Path
import pandas as pd


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
REPORT_DIR = PROJECT_ROOT / "reports"


# ==========================================
# 2. IDENTIFY DATE COLUMNS
# ==========================================

def is_date_column(column_name):

    name = column_name.lower()

    date_keywords = [
        "date",
        "timestamp",
        "datetime"
    ]

    return any(keyword in name for keyword in date_keywords)


# ==========================================
# 3. PROFILE DATE COLUMN
# ==========================================

def profile_date_column(df, file_path, column):

    series = df[column]

    # Convert values into datetime
    parsed_dates = pd.to_datetime(
        series,
        errors="coerce",
        format="mixed"
    )

    total_rows = len(series)

    missing_count = int(series.isna().sum())

    invalid_count = int(
        (series.notna() & parsed_dates.isna()).sum()
    )

    valid_count = int(parsed_dates.notna().sum())

    result = {

        "dataset": file_path.parent.name,

        "table": file_path.stem,

        "column": column,

        "total_rows": total_rows,

        "original_missing_values": missing_count,

        "valid_dates": valid_count,

        "invalid_dates": invalid_count,

        "invalid_percentage": round(
            invalid_count / total_rows * 100, 2
        ) if total_rows else 0,

        "minimum_date": (
            parsed_dates.min()
            if valid_count else None
        ),

        "maximum_date": (
            parsed_dates.max()
            if valid_count else None
        )
    }

    return result


# ==========================================
# 4. RUN DATE PROFILING
# ==========================================

def run_date_profiling():

    parquet_files = sorted(
        INTERIM_DIR.rglob("*.parquet")
    )

    records = []

    failed_files = []

    for file_path in parquet_files:

        try:

            df = pd.read_parquet(file_path)

            for column in df.columns:

                if is_date_column(column):

                    result = profile_date_column(
                        df,
                        file_path,
                        column
                    )

                    records.append(result)

                    print(
                        f"{file_path.stem}.{column} : SUCCESS"
                    )

        except Exception as error:

            failed_files.append({
                "file": str(file_path),
                "error": str(error)
            })

            print(
                f"{file_path.name} : FAILED - {error}"
            )

    return records, failed_files


# ==========================================
# 5. SAVE REPORT
# ==========================================

def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    records, failed_files = run_date_profiling()

    report_df = pd.DataFrame(records)

    report_path = (
        REPORT_DIR / "date_profiling_report.csv"
    )

    report_df.to_csv(
        report_path,
        index=False
    )

    print("\nSCIO - DATE PROFILING SUMMARY")
    print("-" * 45)

    print(f"Date columns identified: {len(records)}")

    print(f"Failed files: {len(failed_files)}")

    print(f"\nReport saved: {report_path}")


if __name__ == "__main__":
    main()