import pandas as pd


def create_calendar_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate calendar-based features from the date column.
    """
    df = df.copy()

    if "date" not in df.columns:
        raise KeyError("Required column 'date' is missing.")

    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        raise TypeError("The 'date' column must have a datetime dtype.")

    df["year"] = df["date"].dt.year.astype("int32")
    df["month"] = df["date"].dt.month.astype("int32")
    df["day"] = df["date"].dt.day.astype("int32")
    df["day_of_week"] = df["date"].dt.day_of_week.astype("int32")
    df["day_of_year"] = df["date"].dt.day_of_year.astype("int32")
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype("int16")
    df["is_weekend"] = (df["day_of_week"] >= 5).astype("int8")

    return df


def build_store_item_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate calendar, lag, and rolling features for store-item demand.
    """
    required_columns = {"date", "store", "item", "sales"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise KeyError(f"Missing required columns: {sorted(missing_columns)}")

    if not pd.api.types.is_datetime64_any_dtype(df["date"]):
        raise TypeError("The 'date' column must have a datetime dtype.")

    df = df.copy()

    df = df.sort_values(
        ["store", "item", "date"]
    ).reset_index(drop=True)

    df = create_calendar_features(df)

    grouped = df.groupby(["store", "item"])["sales"]

    for lag in [1, 7, 14, 28]:
        df[f"lag_{lag}"] = grouped.transform(
            lambda x: x.shift(lag)
        )

    for window in [7, 30]:
        df[f"rolling_mean_{window}"] = grouped.transform(
            lambda x: x.shift(1).rolling(window).mean()
        )

    df["rolling_std_7"] = grouped.transform(
        lambda x: x.shift(1).rolling(7).std()
    )

    return df