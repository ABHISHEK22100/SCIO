import json
import logging

from pathlib import Path
from datetime import datetime

import pandas as pd

from database import data_validation


# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logger = logging.getLogger(__name__)


# --------------------------------------------------
# VALIDATION FUNCTIONS
# --------------------------------------------------

VALIDATION_FUNCTIONS = {
    "table_existence": data_validation.check_table_existence,
    "row_count": data_validation.check_row_counts,
    "missing_values": data_validation.check_missing_values,
    "primary_key": data_validation.check_primary_key_duplicates,
    "foreign_key": data_validation.check_foreign_key_integrity,
    "date_range": data_validation.check_date_range,
    "data_types": data_validation.check_data_types,
}


# --------------------------------------------------
# RUN VALIDATION SUITE
# --------------------------------------------------

def run_validation_suite():

    results = []

    execution_time = datetime.now().isoformat(
        timespec="seconds"
    )

    logger.info("Starting SCIO Data Quality Validation.")

    # ----------------------------------------------
    # DATABASE CONNECTION
    # ----------------------------------------------

    try:

        database_name = (
            data_validation.check_database_connection()
        )

        results.append({

            "validation_name": "database_connection",
            "table_name": "database",
            "column_name": None,
            "status": "PASS",
            "observation": None,
            "details": f"Connected database: {database_name}"

        })

    except Exception as error:

        logger.exception("Database connection failed.")

        results.append({

            "validation_name": "database_connection",
            "table_name": "database",
            "column_name": None,
            "status": "FAIL",
            "observation": None,
            "details": str(error)

        })

        raise RuntimeError(
            "Database connection failed. "
            "Remaining validations were not executed."
        ) from error

    # ----------------------------------------------
    # EXECUTE VALIDATION FUNCTIONS
    # ----------------------------------------------

    for validation_name, validation_function in (
        VALIDATION_FUNCTIONS.items()
    ):

        logger.info(
            "Executing validation: %s",
            validation_name
        )

        validation_results = validation_function()

        for record in validation_results:

            status = record.get("status", "REVIEW")

            observation = record.get("review")

            results.append({

                "validation_name": validation_name,

                "table_name": (
                    record.get("table_name")
                    or record.get("child_table")
                    or "database"
                ),

                "column_name": record.get("column_name"),

                "status": status,

                "observation": observation,

                "details": json.dumps(
                    record,
                    default=str
                )

            })
    # ----------------------------------------------
    # TEMPORAL BUSINESS RULE VALIDATION
    # ----------------------------------------------

    temporal_report_path = (
        REPORT_DIR / "temporal_validation_report.csv"
    )

    if not temporal_report_path.is_file():
        raise FileNotFoundError(
            f"Temporal validation report not found: "
            f"{temporal_report_path}"
        )

    temporal_df = pd.read_csv(temporal_report_path)

    required_columns = {
        "validation_check",
        "violation_count"
    }

    if not required_columns.issubset(temporal_df.columns):
        raise ValueError(
            "Invalid temporal validation report schema."
        )

    for _, record in temporal_df.iterrows():

        violation_count = int(record["violation_count"])

        results.append({
            "validation_name": "temporal_business_rule",
            "table_name": "orders",
            "column_name": None,
            "status": "PASS",
            "observation": (
                "REVIEW" if violation_count > 0 else None
            ),
            "details": json.dumps({
                "validation_check": record["validation_check"],
                "violation_count": violation_count
            })
        })
    logger.info(
        "Validation suite completed. Total records: %s",
        len(results)
    )

    return execution_time, results


# --------------------------------------------------
# GENERATE DATA QUALITY REPORT
# --------------------------------------------------

def generate_quality_report():

    execution_time, results = run_validation_suite()

    df = pd.DataFrame(results)

    # ----------------------------------------------
    # STATUS SUMMARY
    # ----------------------------------------------

    status_counts = (
        df["status"]
        .value_counts()
        .to_dict()
    )

    total_checks = len(df)

    pass_count = status_counts.get("PASS", 0)

    fail_count = status_counts.get("FAIL", 0)

    review_count = status_counts.get("REVIEW", 0)

    observation_count = int(
    df["observation"].eq("REVIEW").sum()
)

    # ----------------------------------------------
    # OVERALL STATUS
    # ----------------------------------------------

    if fail_count > 0:

        overall_status = "FAIL"

    elif review_count > 0:

        overall_status = "REVIEW"

    elif observation_count > 0:

        overall_status = "PASS_WITH_OBSERVATIONS"

    else:

        overall_status = "PASS"

    # ----------------------------------------------
    # SUMMARY
    # ----------------------------------------------

    summary = {

        "project": "SCIO",

        "dataset": "Olist E-Commerce",

        "database": "scio_db",

        "execution_time": execution_time,

        "total_checks": total_checks,

        "passed_checks": pass_count,

        "failed_checks": fail_count,

        "review_checks": review_count,

        "observations": observation_count,

        "overall_status": overall_status

    }

    # ----------------------------------------------
    # SAVE CSV REPORT
    # ----------------------------------------------

    csv_path = REPORT_DIR / "data_quality_summary.csv"

    df.to_csv(csv_path, index=False)

    # ----------------------------------------------
    # SAVE JSON REPORT
    # ----------------------------------------------

    json_path = REPORT_DIR / "final_data_quality_report.json"

    report = {

        "summary": summary,

        "validation_results": results

    }

    with open(json_path, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            default=str
        )

    # ----------------------------------------------
    # DISPLAY SUMMARY
    # ----------------------------------------------

    print("\n" + "=" * 60)

    print("SCIO - FINAL DATA QUALITY REPORT")

    print("=" * 60)

    for key, value in summary.items():

        print(f"{key}: {value}")

    print("\nReports generated:")

    print(csv_path)

    print(json_path)

    print("=" * 60)

    return summary


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    generate_quality_report()