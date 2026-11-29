import pandas as pd


def transform_olist_order_items(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply validated transformations to the Olist integrated
    order-item dataset.

    Returns a transformed copy without modifying the input.
    """

    transformed_df = df.copy()

    # 1. Validate required columns
    required_columns = [
        "shipping_limit_date",
        "payment_count",
        "payment_types",
        "max_installments",
        "review_count",
        "order_delivered_customer_date",
        "order_purchase_timestamp",
        "order_estimated_delivery_date"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in transformed_df.columns
    ]

    if missing_columns:
        raise KeyError(
            f"Required columns missing: {missing_columns}"
        )

    if not transformed_df.columns.is_unique:
        raise ValueError("Duplicate column names detected.")

    # 2. Standardize date columns
    date_columns = [
        "shipping_limit_date",
        "order_delivered_customer_date",
        "order_purchase_timestamp",
        "order_estimated_delivery_date"
    ]

    for col in date_columns:
        original = transformed_df[col]
        converted = pd.to_datetime(original, errors="coerce")

        invalid_mask = original.notna() & converted.isna()

        if invalid_mask.any():
            raise ValueError(
                f"Invalid dates found in {col}: "
                f"{invalid_mask.sum()} records"
            )

        transformed_df[col] = converted

    # 3. Validate and convert count columns
    count_columns = [
        "payment_count",
        "payment_types",
        "max_installments",
        "review_count"
    ]

    for col in count_columns:
        values = transformed_df[col].dropna()

        if values.mod(1).ne(0).any():
            raise ValueError(
                f"Fractional values found in {col}"
            )

        transformed_df[col] = transformed_df[col].astype("Int64")

    # 4. Standardize seller column names
    seller_mapping = {
        "seller_zip_code_prefix_x": "seller_zip_code_prefix",
        "seller_city_x": "seller_city",
        "seller_state_x": "seller_state"
    }

    rename_mapping = {
        old: new
        for old, new in seller_mapping.items()
        if old in transformed_df.columns
    }

    for old, new in rename_mapping.items():
        if new in transformed_df.columns:
            raise ValueError(
                f"Cannot rename {old}: {new} already exists."
            )

    transformed_df = transformed_df.rename(
        columns=rename_mapping
    )

    # 5. Calculate delivery time in days
    transformed_df["delivery_time_days"] = (
        transformed_df["order_delivered_customer_date"]
        - transformed_df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    # 6. Calculate delivery delay in days
    transformed_df["delivery_delay_days"] = (
        transformed_df["order_delivered_customer_date"]
        - transformed_df["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    # 7. Create late delivery indicator
    transformed_df["is_late_delivery"] = pd.Series(
        pd.NA,
        index=transformed_df.index,
        dtype="Int8"
    )

    valid_delivery = transformed_df[
        "delivery_delay_days"
    ].notna()

    transformed_df.loc[
        valid_delivery, "is_late_delivery"
    ] = (
        transformed_df.loc[
            valid_delivery, "delivery_delay_days"
        ] > 0
    ).astype("int8")

    return transformed_df