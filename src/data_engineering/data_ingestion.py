
from pathlib import Path
import pandas as pd
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
REPORT_DIR = PROJECT_ROOT / "reports"


DATASETS = {
    "olist": {
        "raw_dir": RAW_DATA_DIR,
        "interim_dir": INTERIM_DIR / "olist",
        "files": {
            "customers": "olist_customers_dataset.csv",
            "geolocation": "olist_geolocation_dataset.csv",
            "order_items": "olist_order_items_dataset.csv",
            "payments": "olist_order_payments_dataset.csv",
            "reviews": "olist_order_reviews_dataset.csv",
            "orders": "olist_orders_dataset.csv",
            "products": "olist_products_dataset.csv",
            "sellers": "olist_sellers_dataset.csv",
            "category_translation": "product_category_name_translation.csv",
        },
    },

    "store_item_demand": {
        "raw_dir": RAW_DATA_DIR / "store_item_demand",
        "interim_dir": INTERIM_DIR / "store_item_demand",
        "files": {
            "train": "train.csv",
            "test": "test.csv",
            "sample_submission": "sample_submission.csv",
        },
    },

    "inventory": {
        "raw_dir": RAW_DATA_DIR / "inventory",
        "interim_dir": INTERIM_DIR / "inventory",
        "files": {
            "inventory": "supply_chain_dataset1.csv",
        },
    },
}


def ingest_dataset(dataset_name, config):
    """Load CSV files and persist them as Parquet."""

    datasets = {}
    report = []

    raw_dir = config["raw_dir"]
    interim_dir = config["interim_dir"]

    interim_dir.mkdir(parents=True, exist_ok=True)

    for name, filename in config["files"].items():

        file_path = raw_dir / filename
        parquet_path = interim_dir / f"{name}.parquet"

        ingestion_status = "FAILED"
        persistence_status = "NOT_ATTEMPTED"

        try:
            if not file_path.is_file():
                raise FileNotFoundError(
                    f"Source file not found: {file_path}"
                )

            df = pd.read_csv(file_path)

            memory_mb = round(
                df.memory_usage(deep=True).sum() / (1024 ** 2), 2
            )

            ingestion_status = "SUCCESS"
            datasets[name] = df

            df.to_parquet(parquet_path, index=False)

            persistence_status = "SUCCESS"

            report.append({
                "dataset": dataset_name,
                "file": filename,
                "ingestion_status": ingestion_status,
                "persistence_status": persistence_status,
                "rows": len(df),
                "columns": len(df.columns),
                "memory_mb": memory_mb,
                "parquet_path": str(
                    parquet_path.relative_to(PROJECT_ROOT)
                ),
                "error": None,
            })

        except Exception as error:

            report.append({
                "dataset": dataset_name,
                "file": filename,
                "ingestion_status": ingestion_status,
                "persistence_status": persistence_status,
                "rows": None,
                "columns": None,
                "memory_mb": None,
                "parquet_path": None,
                "error": str(error),
            })

    return datasets, report


def run_ingestion(dataset_name):
    """Run ingestion for one selected dataset."""

    if dataset_name not in DATASETS:
        raise ValueError(
            f"Unknown dataset: {dataset_name}. "
            f"Available datasets: {list(DATASETS)}"
        )

    config = DATASETS[dataset_name]

    datasets, report = ingest_dataset(dataset_name, config)

    return datasets, report

def ingest_automotive_data():
    """Load XLSB worksheets and persist them as Parquet."""

    raw_dir = RAW_DATA_DIR / "automotive"
    interim_dir = INTERIM_DIR / "automotive"

    file_path = (
        raw_dir / "2020_dataset_OfAutomotiveProductionNetwork.xlsb"
    )

    interim_dir.mkdir(parents=True, exist_ok=True)

    report = []

    try:
        worksheets = pd.read_excel(
            file_path,
            sheet_name=None,
            engine="pyxlsb"
        )

        for sheet_name, df in worksheets.items():

            safe_name = re.sub(
                r"[^a-zA-Z0-9_-]+",
                "_",
                sheet_name.strip()
            ).strip("_").lower()

            parquet_path = interim_dir / f"{safe_name}.parquet"

            try:
                df.to_parquet(parquet_path, index=False)

                report.append({
                    "dataset": "automotive",
                    "file": sheet_name,
                    "ingestion_status": "SUCCESS",
                    "persistence_status": "SUCCESS",
                    "rows": len(df),
                    "columns": len(df.columns),
                    "memory_mb": round(
                        df.memory_usage(deep=True).sum() / (1024 ** 2), 2
                    ),
                    "parquet_path": str(
                        parquet_path.relative_to(PROJECT_ROOT)
                    ),
                    "error": None,
                })

            except Exception as error:
                report.append({
                    "dataset": "automotive",
                    "file": sheet_name,
                    "ingestion_status": "SUCCESS",
                    "persistence_status": "FAILED",
                    "rows": len(df),
                    "columns": len(df.columns),
                    "error": str(error),
                })

    except Exception as error:
        report.append({
            "dataset": "automotive",
            "file": None,
            "ingestion_status": "FAILED",
            "persistence_status": "NOT_ATTEMPTED",
            "error": str(error),
        })

    return report

def main():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    all_reports = []

    for dataset_name in DATASETS:

        print(f"\nProcessing: {dataset_name}")

        datasets, report = run_ingestion(dataset_name)

        all_reports.extend(report)

        successful = sum(
            item["ingestion_status"] == "SUCCESS"
            for item in report
        )

        persisted = sum(
            item["persistence_status"] == "SUCCESS"
            for item in report
        )

        print(f"Ingested: {successful}/{len(report)}")
        print(f"Persisted: {persisted}/{len(report)}")

    print("\nProcessing: automotive")

    automotive_report = ingest_automotive_data()
    all_reports.extend(automotive_report)

    report_df = pd.DataFrame(all_reports)

    report_path = REPORT_DIR / "data_ingestion_report.csv"

    report_df.to_csv(report_path, index=False)

    print("\nSCIO - Data Ingestion Summary\n")
    print(report_df.to_string(index=False))

    total_ingested = (
        report_df["ingestion_status"] == "SUCCESS"
    ).sum()

    total_persisted = (
        report_df["persistence_status"] == "SUCCESS"
    ).sum()

    print(f"\nTotal files ingested: {total_ingested}")
    print(f"Total files persisted: {total_persisted}")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
