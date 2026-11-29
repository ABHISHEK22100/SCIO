
import sys
import json
import logging
import yaml

from pathlib import Path
from datetime import datetime, timezone

import pandas as pd


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from data_engineering.transformation import transform_olist_order_items


CONFIG_FILE = PROJECT_ROOT / "configs" / "pipeline.yaml"


# ==================================================
# 2. CONFIGURATION LOADER
# ==================================================

def load_config():

    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_FILE}"
        )

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Invalid pipeline configuration.")

    required_sections = [
        "pipeline",
        "paths",
        "execution",
        "logging"
    ]

    for section in required_sections:
        if section not in config:
            raise ValueError(
                f"Missing configuration section: {section}"
            )

    required_paths = [
        "input",
        "output",
        "report",
        "log"
    ]

    for path_name in required_paths:
        if path_name not in config["paths"]:
            raise ValueError(
                f"Missing path configuration: {path_name}"
            )

    return config


# ==================================================
# 3. PATH RESOLVER
# ==================================================

def resolve_path(relative_path):

    path = Path(relative_path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path


# ==================================================
# 4. LOGGING CONFIGURATION
# ==================================================

def setup_logging(log_file, logging_config):

    log_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    log_level = getattr(
        logging,
        str(logging_config.get("level", "INFO")).upper(),
        None
    )

    if not isinstance(log_level, int):
        raise ValueError("Invalid logging level.")

    log_format = logging_config.get(
        "format",
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.FileHandler(
                log_file,
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ],
        force=True
    )


# ==================================================
# 5. MAIN PIPELINE
# ==================================================

def run_pipeline():

    start_time = datetime.now(timezone.utc)

    report_path = (
        PROJECT_ROOT
        / "reports"
        / "pipeline_execution_report.json"
    )

    report = {
        "pipeline": "Olist Order Item Transformation",
        "status": "FAILED",
        "start_time": start_time.isoformat()
    }

    try:

        # Load configuration
        config = load_config()

        paths = config["paths"]
        execution = config["execution"]
        logging_config = config["logging"]

        input_file = resolve_path(paths["input"])
        output_file = resolve_path(paths["output"])

        report_path = resolve_path(paths["report"])
        log_file = resolve_path(paths["log"])

        setup_logging(log_file, logging_config)

        logging.info("Pipeline execution started.")

        # Check input
        if not input_file.exists():
            raise FileNotFoundError(
                f"Input file not found: {input_file}"
            )

        # Prevent accidental overwrite
        if output_file.exists():

            if not execution.get("overwrite", False):
                raise FileExistsError(
                    f"Output already exists: {output_file}"
                )

            logging.warning(
                "Existing output will be overwritten."
            )

        # Load input
        logging.info("Loading input Parquet file.")

        df = pd.read_parquet(input_file)

        input_rows = len(df)

        logging.info(f"Input rows: {input_rows}")

        # Transform
        logging.info("Starting data transformation.")

        transformed_df = transform_olist_order_items(df)

        # Row count validation
        if execution.get("validate_row_count", True):

            if len(transformed_df) != input_rows:
                raise ValueError(
                    "Input and output row counts do not match."
                )

        # Column validation
        required_columns = [
            "delivery_time_days",
            "delivery_delay_days",
            "is_late_delivery"
        ]

        if execution.get("validate_output_columns", True):

            missing_columns = [
                col for col in required_columns
                if col not in transformed_df.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"Missing expected columns: {missing_columns}"
                )

        logging.info("Output validation passed.")

        # Save output
        output_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        transformed_df.to_parquet(
            output_file,
            index=False
        )

        # Verify saved file
        saved_df = pd.read_parquet(output_file)

        if len(saved_df) != len(transformed_df):
            raise ValueError(
                "Saved output row count mismatch."
            )

        logging.info("Pipeline output saved successfully.")

        # Success report
        report.update({
            "status": "SUCCESS",
            "pipeline_name": config["pipeline"]["name"],
            "pipeline_version": config["pipeline"].get("version"),
            "input_file": str(input_file),
            "output_file": str(output_file),
            "input_rows": input_rows,
            "output_rows": len(saved_df),
            "input_columns": len(df.columns),
            "output_columns": len(saved_df.columns),
            "validated_features": required_columns
        })

    except Exception as error:

        logging.exception("Pipeline execution failed.")

        report["error"] = str(error)

        raise

    finally:

        end_time = datetime.now(timezone.utc)

        report["end_time"] = end_time.isoformat()

        report["execution_time_seconds"] = round(
            (end_time - start_time).total_seconds(),
            2
        )

        report_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4
            )

        logging.info(
            f"Execution report saved: {report_path}"
        )


# ==================================================
# 6. ENTRY POINT
# ==================================================

if __name__ == "__main__":

    run_pipeline()
