
from pathlib import Path
import pandas as pd


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "interim" / "inventory"
REPORT_DIR = PROJECT_ROOT / "reports"

INPUT_FILE = DATA_DIR / "inventory.parquet"


# =====================================================
# 2. COLUMN CONFIGURATION
# =====================================================

TARGET_COLUMNS = [
    "Stockout_Flag",
    "Order_Quantity",
    "Promotion_Flag"
]

ENTITY_COLUMNS = [
    "SKU_ID",
    "Warehouse_ID",
    "Supplier_ID",
    "Region"
]


# =====================================================
# 3. LOAD DATA
# =====================================================

def load_inventory_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Inventory file not found: {INPUT_FILE}"
        )

    df = pd.read_parquet(INPUT_FILE)

    print("\nSCIO - INVENTORY DATASET")
    print("-" * 50)

    print("Shape:", df.shape)
    print("Total columns:", len(df.columns))

    return df


# =====================================================
# 4. TARGET COLUMN INVESTIGATION
# =====================================================

def investigate_target_columns(df):

    summary_records = []
    distribution_records = []

    for column in TARGET_COLUMNS:

        if column not in df.columns:
            print(f"WARNING: {column} not found")
            continue

        series = df[column]

        total_rows = len(series)

        zero_count = int((series == 0).sum())

        summary_records.append({

            "column": column,

            "total_rows": total_rows,

            "missing_values": int(series.isna().sum()),

            "unique_values": int(series.nunique(dropna=True)),

            "zero_count": zero_count,

            "zero_percentage": round(
                (zero_count / total_rows) * 100, 2
            ) if total_rows else 0,

            "constant_column": series.nunique(dropna=True) <= 1

        })

        counts = series.value_counts(dropna=False)

        for value, count in counts.items():

            distribution_records.append({

                "column": column,

                "value": str(value),

                "count": int(count),

                "percentage": round(
                    count / total_rows * 100, 2
                ) if total_rows else 0

            })

    return summary_records, distribution_records


# =====================================================
# 5. DATE INVESTIGATION
# =====================================================

def investigate_dates(df):

    date_column = "Date"

    if date_column not in df.columns:
        raise KeyError("Date column not found")

    dates = pd.to_datetime(
        df[date_column],
        errors="coerce"
    )

    return {

        "minimum_date": str(dates.min()),

        "maximum_date": str(dates.max()),

        "unique_dates": int(dates.nunique()),

        "invalid_dates": int(dates.isna().sum()),

        "missing_dates": int(dates.isna().sum())

    }


# =====================================================
# 6. ENTITY INVESTIGATION
# =====================================================

def investigate_entities(df):

    entity_records = []

    for column in ENTITY_COLUMNS:

        if column not in df.columns:

            print(f"WARNING: Entity column not found: {column}")

            continue

        entity_records.append({

            "column": column,

            "total_rows": len(df),

            "unique_values": int(df[column].nunique()),

            "missing_values": int(df[column].isna().sum())

        })

    return entity_records


# =====================================================
# 7. SAVE REPORTS
# =====================================================

def save_reports(
    summary_records,
    distribution_records,
    date_summary,
    entity_records
):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    pd.DataFrame(summary_records).to_csv(
        REPORT_DIR / "inventory_anomaly_summary.csv",
        index=False
    )

    pd.DataFrame(distribution_records).to_csv(
        REPORT_DIR / "inventory_value_distribution.csv",
        index=False
    )

    pd.DataFrame([date_summary]).to_csv(
        REPORT_DIR / "inventory_date_summary.csv",
        index=False
    )

    pd.DataFrame(entity_records).to_csv(
        REPORT_DIR / "inventory_entity_summary.csv",
        index=False
    )


# =====================================================
# 8. MAIN EXECUTION
# =====================================================

def main():

    df = load_inventory_data()

    # Target investigation
    summary, distributions = investigate_target_columns(df)

    # Date investigation
    date_summary = investigate_dates(df)

    # Entity investigation
    entities = investigate_entities(df)

    # Save reports
    save_reports(
        summary,
        distributions,
        date_summary,
        entities
    )

    # Display results
    print("\nTARGET COLUMN SUMMARY")
    print("-" * 50)

    print(
        pd.DataFrame(summary).to_string(index=False)
    )

    print("\nDATE SUMMARY")
    print("-" * 50)

    print(pd.DataFrame([date_summary]).to_string(index=False))

    print("\nENTITY SUMMARY")
    print("-" * 50)

    print(
        pd.DataFrame(entities).to_string(index=False)
    )

    print("\nSCIO - INVENTORY INVESTIGATION")
    print("-" * 50)

    print("Target columns investigated:", len(summary))
    print("Entity columns investigated:", len(entities))

    print("Reports generated successfully!")

    print("\nReport directory:", REPORT_DIR)


if __name__ == "__main__":
    main()
