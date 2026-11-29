from pathlib import Path
import pandas as pd


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "interim" / "automotive"

REPORT_DIR = PROJECT_ROOT / "reports"


# ==========================================
# 2. TARGET COLUMNS
# ==========================================

TARGET_COLUMNS = {

    "products": [
        "transportation_size_s"
    ],

    "initial_inventories": [
        "safety_stock",
        "max_inventory",
        "period_t"
    ],

    "max_flow_group_per_arc": [
        "planned_flow"
    ],

    "operations": [
        "output_quantity_out_nxy",
        "alpha_nxy"
    ],

    "demands": [
        "node_n",
        "demand_d_npt"
    ]
}


# ==========================================
# 3. COLUMN INVESTIGATION
# ==========================================

def investigate_column(df, table_name, column):

    series = df[column]

    total_rows = len(series)

    missing_count = int(series.isna().sum())

    unique_count = int(series.nunique(dropna=True))

    result = {

        "table": table_name,

        "column": column,

        "total_rows": total_rows,

        "missing_count": missing_count,

        "unique_count": unique_count,

        "zero_count": None,

        "minimum": None,

        "maximum": None,

        "constant": unique_count <= 1
    }

    if pd.api.types.is_numeric_dtype(series):

        result["zero_count"] = int(
            (series == 0).sum()
        )

        result["minimum"] = series.min()

        result["maximum"] = series.max()

    return result


# ==========================================
# 4. RUN INVESTIGATION
# ==========================================

def run_investigation():

    summary_records = []

    distribution_records = []

    for table_name, columns in TARGET_COLUMNS.items():

        file_path = DATA_DIR / f"{table_name}.parquet"

        df = pd.read_parquet(file_path)

        print(f"\nTABLE: {table_name}")
        print(f"Rows: {len(df)}")

        for column in columns:

            if column not in df.columns:

                print(f"{column}: COLUMN NOT FOUND")

                continue

            result = investigate_column(
                df,
                table_name,
                column
            )

            summary_records.append(result)

            value_counts = (
                df[column]
                .value_counts(dropna=False)
            )

            for value, count in value_counts.items():

                distribution_records.append({

                    "table": table_name,

                    "column": column,

                    "value": str(value),

                    "count": int(count),

                    "percentage": round(
                        count / len(df) * 100, 2
                    ) if len(df) else 0

                })

            print(
                f"{column}: "
                f"unique={result['unique_count']}, "
                f"missing={result['missing_count']}, "
                f"zero={result['zero_count']}"
            )

    return summary_records, distribution_records


# ==========================================
# 5. SAVE REPORTS
# ==========================================

def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    summary_records, distribution_records = (
        run_investigation()
    )

    summary_df = pd.DataFrame(summary_records)

    distribution_df = pd.DataFrame(distribution_records)

    summary_path = (
        REPORT_DIR / "automotive_anomaly_summary.csv"
    )

    distribution_path = (
        REPORT_DIR / "automotive_value_distribution.csv"
    )

    summary_df.to_csv(
        summary_path,
        index=False
    )

    distribution_df.to_csv(
        distribution_path,
        index=False
    )

    print("\nSCIO - AUTOMOTIVE ANOMALY INVESTIGATION")
    print("-" * 50)

    print("Columns investigated:", len(summary_df))

    print("Reports generated successfully!")

    print("Summary:", summary_path)

    print("Distribution:", distribution_path)


if __name__ == "__main__":
    main()