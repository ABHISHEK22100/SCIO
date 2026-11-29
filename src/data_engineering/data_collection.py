from pathlib import Path
from datetime import datetime
import csv
import json


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "reports"


DATASETS = {
    "olist": {
        "path": ".",
        "expected_files": [
            "olist_customers_dataset.csv",
            "olist_geolocation_dataset.csv",
            "olist_order_items_dataset.csv",
            "olist_order_payments_dataset.csv",
            "olist_order_reviews_dataset.csv",
            "olist_orders_dataset.csv",
            "olist_products_dataset.csv",
            "olist_sellers_dataset.csv",
            "product_category_name_translation.csv",
        ],
    },
    "store_item_demand": {
        "path": "store_item_demand",
        "expected_files": [
            "train.csv",
            "test.csv",
            "sample_submission.csv",
        ],
    },
    "inventory": {
    "path": "inventory",
    "expected_files": [
        "supply_chain_dataset1.csv"
    ],
},
    "automotive": {
        "path": "automotive",
        "expected_files": [
            "2020_dataset_OfAutomotiveProductionNetwork.xlsb"
        ],
    },
}


def get_file_metadata(file_path, dataset_name):
    """Extract basic metadata from a source file."""

    size = file_path.stat().st_size

    return {
        "dataset": dataset_name,
        "file_name": file_path.name,
        "file_path": str(file_path.relative_to(RAW_DATA_DIR)),
        "extension": file_path.suffix.lower(),
        "size_bytes": size,
        "size_kb": round(size / 1024, 2),
        "is_empty": size == 0,
    }


def scan_dataset(dataset_name, config):
    """Discover files and check expected file availability."""

    dataset_path = RAW_DATA_DIR / config["path"]

    if not dataset_path.is_dir():
        return [], {
            "dataset": dataset_name,
            "status": "MISSING_DIRECTORY",
            "files_found": 0,
            "missing_files": [],
        }

    if dataset_name == "olist":
        files = sorted(
        path for path in dataset_path.iterdir()
        if path.is_file()
    )
    else:
        files = sorted(
        path for path in dataset_path.rglob("*")
        if path.is_file()
    )

    records = [
        get_file_metadata(path, dataset_name)
        for path in files
    ]

    expected_files = config["expected_files"]

    if expected_files is None:
        missing_files = []
        status = "DISCOVERY_ONLY"
    else:
        discovered = {path.name for path in files}

        missing_files = [
            name for name in expected_files
            if name not in discovered
        ]

        status = (
            "MISSING_EXPECTED_FILES"
            if missing_files
            else "EXPECTED_FILES_PRESENT"
        )

    summary = {
        "dataset": dataset_name,
        "status": status,
        "files_found": len(files),
        "missing_files": missing_files,
        "empty_files": [
            record["file_name"]
            for record in records
            if record["is_empty"]
        ],
    }

    return records, summary


def generate_reports(records, summaries):
    """Save file inventory and dataset summary."""

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    csv_path = REPORT_DIR / "data_collection_inventory.csv"
    json_path = REPORT_DIR / "data_collection_summary.json"

    fieldnames = [
        "dataset",
        "file_name",
        "file_path",
        "extension",
        "size_bytes",
        "size_kb",
        "is_empty",
    ]

    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    report = {
        "project": "SCIO",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_files": len(records),
        "datasets": summaries,
    }

    with json_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return csv_path, json_path


def main():
    if not RAW_DATA_DIR.is_dir():
        raise FileNotFoundError(
            f"Raw data directory not found: {RAW_DATA_DIR}"
        )

    all_records = []
    all_summaries = []

    for dataset_name, config in DATASETS.items():
        records, summary = scan_dataset(dataset_name, config)

        all_records.extend(records)
        all_summaries.append(summary)

        print(
            f"{dataset_name}: "
            f"{summary['status']} "
            f"({summary['files_found']} files)"
        )

        if summary["missing_files"]:
            print("Missing:", summary["missing_files"])

        if summary["empty_files"]:
            print("Empty:", summary["empty_files"])

    csv_path, json_path = generate_reports(
        all_records,
        all_summaries
    )

    print(f"\nTotal files discovered: {len(all_records)}")
    print(f"Inventory report: {csv_path}")
    print(f"Summary report: {json_path}")


if __name__ == "__main__":
    main()