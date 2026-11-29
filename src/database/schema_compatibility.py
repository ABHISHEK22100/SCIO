from pathlib import Path
from collections import Counter

import pandas as pd
from sqlalchemy import inspect

from database.connection import get_engine


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "olist"
REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_FILE = REPORT_DIR / "schema_validation_report.csv"


# PostgreSQL tables and corresponding Parquet files

TABLE_FILES = {
    "category_translation": "category_translation.parquet",
    "customers": "customers.parquet",
    "products": "products.parquet",
    "sellers": "sellers.parquet",
    "orders": "orders.parquet",
    "order_items": "order_items.parquet",
    "payments": "payments.parquet",
    "reviews": "reviews.parquet",
}


# =====================================================
# 2. SCHEMA VALIDATION
# =====================================================

def check_schema_compatibility():

    engine = get_engine()

    validation_results = []

    try:

        inspector = inspect(engine)

        print("\nSCIO SCHEMA VALIDATION")
        print("=" * 60)

        for table_name, file_name in TABLE_FILES.items():

            file_path = PROCESSED_DIR / file_name

            result = {
                "table_name": table_name,
                "source_file": file_name,
                "source_file_exists": file_path.exists(),
                "postgres_table_exists": False,
                "source_column_count": 0,
                "destination_column_count": 0,
                "duplicate_source_columns": "",
                "missing_in_parquet": "",
                "extra_in_parquet": "",
                "status": "FAIL",
                "error": ""
            }

            try:

                # -------------------------------------
                # Check 1: Source file existence
                # -------------------------------------

                if not file_path.exists():
                    raise FileNotFoundError(
                        f"Parquet file not found: {file_path}"
                    )

                # -------------------------------------
                # Check 2: PostgreSQL table existence
                # -------------------------------------

                table_exists = inspector.has_table(
                    table_name,
                    schema="public"
                )

                result["postgres_table_exists"] = table_exists

                if not table_exists:
                    raise ValueError(
                        f"PostgreSQL table not found: {table_name}"
                    )

                # -------------------------------------
                # Check 3: Read source columns
                # -------------------------------------

                df = pd.read_parquet(file_path)

                source_columns = list(df.columns)

                result["source_column_count"] = len(source_columns)

                # -------------------------------------
                # Check 4: Duplicate column detection
                # -------------------------------------

                duplicate_columns = [
                    column
                    for column, count in Counter(source_columns).items()
                    if count > 1
                ]

                result["duplicate_source_columns"] = ", ".join(
                    map(str, duplicate_columns)
                )

                # -------------------------------------
                # Check 5: PostgreSQL columns
                # -------------------------------------

                destination_columns = [
                    column["name"]
                    for column in inspector.get_columns(
                        table_name,
                        schema="public"
                    )
                ]

                result["destination_column_count"] = len(
                    destination_columns
                )

                # -------------------------------------
                # Check 6: Column comparison
                # -------------------------------------

                source_set = set(source_columns)
                destination_set = set(destination_columns)

                missing_columns = sorted(
                    destination_set - source_set
                )

                extra_columns = sorted(
                    source_set - destination_set
                )

                result["missing_in_parquet"] = ", ".join(
                    missing_columns
                )

                result["extra_in_parquet"] = ", ".join(
                    extra_columns
                )

                # -------------------------------------
                # Final status
                # -------------------------------------

                if (
                    not duplicate_columns
                    and not missing_columns
                    and not extra_columns
                ):
                    result["status"] = "PASS"

                else:
                    result["status"] = "REVIEW"

            except Exception as error:

                result["error"] = str(error)

            validation_results.append(result)

            print(f"\nTable: {table_name}")
            print(f"Status: {result['status']}")

            if result["error"]:
                print(f"Error: {result['error']}")

            if result["status"] == "PASS":
                print("All schema checks passed.")

            else:
                print("Schema issues require review.")

        # ---------------------------------------------
        # Save validation report
        # ---------------------------------------------

        REPORT_DIR.mkdir(parents=True, exist_ok=True)

        report_df = pd.DataFrame(validation_results)

        report_df.to_csv(
            REPORT_FILE,
            index=False
        )

        # ---------------------------------------------
        # Final summary
        # ---------------------------------------------

        passed = (report_df["status"] == "PASS").sum()

        review = (report_df["status"] == "REVIEW").sum()

        failed = (report_df["status"] == "FAIL").sum()

        print("\n" + "=" * 60)
        print("SCHEMA VALIDATION SUMMARY")
        print("=" * 60)

        print(f"Total tables: {len(report_df)}")
        print(f"Passed: {passed}")
        print(f"Review required: {review}")
        print(f"Failed: {failed}")

        print(f"\nReport saved: {REPORT_FILE}")

    finally:

        engine.dispose()


# =====================================================
# 3. MAIN
# =====================================================

if __name__ == "__main__":

    check_schema_compatibility()