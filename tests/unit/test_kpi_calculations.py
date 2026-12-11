import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from analytics.kpi_calculations import (
    calculate_on_time_delivery_rate,
    calculate_late_delivery_rate
)


def test_on_time_delivery_rate():

    df = pd.DataFrame({
        "order_status": [
            "delivered",
            "delivered",
            "delivered",
            "canceled"
        ],
        "actual_date": [
            "2024-01-01",
            "2024-01-05",
            "2024-01-03",
            None
        ],
        "estimated_date": [
            "2024-01-02",
            "2024-01-04",
            "2024-01-03",
            None
        ]
    })

    result = calculate_on_time_delivery_rate(
        df,
        actual_date_col="actual_date",
        estimated_date_col="estimated_date"
    )

    assert result == pytest.approx(66.6667, rel=1e-4)


def test_missing_required_column():

    df = pd.DataFrame({
        "actual_date": ["2024-01-01"]
    })

    with pytest.raises(KeyError):
        calculate_on_time_delivery_rate(
            df,
            actual_date_col="actual_date",
            estimated_date_col="estimated_date"
        )


def test_no_eligible_delivered_orders():

    df = pd.DataFrame({
        "order_status": ["canceled"],
        "actual_date": [None],
        "estimated_date": [None]
    })

    with pytest.raises(ValueError):
        calculate_on_time_delivery_rate(
            df,
            actual_date_col="actual_date",
            estimated_date_col="estimated_date"
        )


def test_original_dataframe_preservation():

    df = pd.DataFrame({
        "order_status": ["delivered"],
        "actual_date": ["2024-01-01"],
        "estimated_date": ["2024-01-02"]
    })

    original_df = df.copy(deep=True)

    calculate_on_time_delivery_rate(
        df,
        actual_date_col="actual_date",
        estimated_date_col="estimated_date"
    )

    pd.testing.assert_frame_equal(df, original_df)

def calculate_late_delivery_rate(
    df: pd.DataFrame,
    actual_date_col: str,
    estimated_date_col: str,
    status_col: str = "order_status",
    delivered_status: str = "delivered"
) -> float:
    """
    Calculate the percentage of eligible delivered orders
    delivered after their estimated delivery date.
    """

    required_columns = [
        actual_date_col,
        estimated_date_col,
        status_col
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise KeyError(
            f"Missing required columns: {missing_columns}"
        )

    delivered_df = df.loc[
        df[status_col].eq(delivered_status)
    ].copy()

    actual_dates = pd.to_datetime(
        delivered_df[actual_date_col],
        errors="coerce"
    )

    estimated_dates = pd.to_datetime(
        delivered_df[estimated_date_col],
        errors="coerce"
    )

    valid_mask = (
        actual_dates.notna()
        & estimated_dates.notna()
    )

    if not valid_mask.any():
        raise ValueError(
            "No eligible delivered orders with valid dates."
        )

    late_deliveries = (
        actual_dates[valid_mask]
        > estimated_dates[valid_mask]
    )

    late_rate = late_deliveries.mean() * 100

    return float(late_rate)
def test_late_delivery_rate():

    df = pd.DataFrame({
        "order_status": [
            "delivered",
            "delivered",
            "delivered",
            "canceled"
        ],
        "actual_date": [
            "2024-01-01",
            "2024-01-05",
            "2024-01-03",
            None
        ],
        "estimated_date": [
            "2024-01-02",
            "2024-01-04",
            "2024-01-03",
            None
        ]
    })

    result = calculate_late_delivery_rate(
        df,
        actual_date_col="actual_date",
        estimated_date_col="estimated_date"
    )

    assert result == pytest.approx(33.3333, rel=1e-4)
