
import pandas as pd


def calculate_on_time_delivery_rate(
    df: pd.DataFrame,
    actual_date_col: str,
    estimated_date_col: str,
    status_col: str = "order_status",
    delivered_status: str = "delivered"
) -> float:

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

    # Compare calendar dates, not timestamps
    actual_dates = actual_dates.dt.normalize()
    estimated_dates = estimated_dates.dt.normalize()

    valid_mask = (
        actual_dates.notna()
        & estimated_dates.notna()
    )

    if not valid_mask.any():
        raise ValueError(
            "No eligible delivered orders with valid dates."
        )

    on_time = (
        actual_dates[valid_mask]
        <= estimated_dates[valid_mask]
    )

    return float(on_time.mean() * 100)


def calculate_late_delivery_rate(
    df: pd.DataFrame,
    actual_date_col: str,
    estimated_date_col: str,
    status_col: str = "order_status",
    delivered_status: str = "delivered"
) -> float:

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

    # Compare calendar dates, not timestamps
    actual_dates = actual_dates.dt.normalize()
    estimated_dates = estimated_dates.dt.normalize()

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

    return float(late_deliveries.mean() * 100)
