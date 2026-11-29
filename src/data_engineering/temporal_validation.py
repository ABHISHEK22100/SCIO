from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "interim" / "olist"
REPORT_DIR = PROJECT_ROOT / "reports"


DATE_COLUMNS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
]


def load_orders():

    df = pd.read_parquet(DATA_DIR / "orders.parquet")

    for column in DATE_COLUMNS:
        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            format="mixed"
        )

    return df


def validate_order_timestamps():

    df = load_orders()

    checks = {
        "approval_before_purchase":
            df["order_approved_at"] < df["order_purchase_timestamp"],

        "carrier_before_approval":
            df["order_delivered_carrier_date"] < df["order_approved_at"],

        "delivery_before_carrier":
            df["order_delivered_customer_date"] < df["order_delivered_carrier_date"],

        "delivery_before_purchase":
            df["order_delivered_customer_date"] < df["order_purchase_timestamp"],

        "delivery_after_estimated_date":
            df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
    }

    results = []

    for name, condition in checks.items():

        results.append({
            "validation_check": name,
            "violation_count": int(condition.fillna(False).sum())
        })

    return pd.DataFrame(results)


def investigate_temporal_anomalies():

    df = load_orders()

    carrier_anomalies = df[
        df["order_delivered_carrier_date"] <
        df["order_approved_at"]
    ]

    delivery_anomalies = df[
        df["order_delivered_customer_date"] <
        df["order_delivered_carrier_date"]
    ]

    delayed_orders = df[
        df["order_delivered_customer_date"] >
        df["order_estimated_delivery_date"]
    ]

    print("\n1. CARRIER BEFORE APPROVAL")
    print(carrier_anomalies["order_status"].value_counts(dropna=False))

    print("\n2. DELIVERY BEFORE CARRIER")
    print(
        delivery_anomalies[
            ["order_id", "order_status"] + DATE_COLUMNS
        ].head(10).to_string(index=False)
    )

    print("\n3. DELIVERY AFTER ESTIMATED DATE")
    print(delayed_orders["order_status"].value_counts(dropna=False))

    print("\nINVESTIGATION SUMMARY")
    print("Carrier anomalies:", len(carrier_anomalies))
    print("Delivery anomalies:", len(delivery_anomalies))
    print("Delayed orders:", len(delayed_orders))

    # Investigate canceled order with delivery timestamp

    canceled_anomaly = delayed_orders[
        delayed_orders["order_status"] == "canceled"
    ]

    print("\nCANCELED ORDER WITH DELIVERY TIMESTAMP")

    print(
        canceled_anomaly[
            ["order_id", "order_status"] + DATE_COLUMNS
        ].to_string(index=False)
    )

        # Cross-table investigation

    if not canceled_anomaly.empty:

        order_id = canceled_anomaly["order_id"].iloc[0]

        order_items = pd.read_parquet(
            DATA_DIR / "order_items.parquet"
        )

        payments = pd.read_parquet(
            DATA_DIR / "payments.parquet"
        )

        print("\nCROSS-TABLE INVESTIGATION")

        print("Order ID:", order_id)

        print("\nORDER ITEMS")

        print(
            order_items[
                order_items["order_id"] == order_id
            ].to_string(index=False)
        )

        print("\nPAYMENT RECORDS")

        print(
            payments[
                payments["order_id"] == order_id
            ].to_string(index=False)
        )

def main():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    results = validate_order_timestamps()

    output_path = REPORT_DIR / "temporal_validation_report.csv"

    results.to_csv(output_path, index=False)

    print("\nSCIO - TEMPORAL VALIDATION")
    print(results.to_string(index=False))

    print(f"\nReport saved: {output_path}")

    # Important: Investigation function call
    investigate_temporal_anomalies()


if __name__ == "__main__":
    main()