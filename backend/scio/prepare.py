"""Build the order-level fact table used by every SCIO module."""

from __future__ import annotations

import pandas as pd

from scio.geo import haversine_km, zip_centroids
from scio.kpis import late_mask
from scio.paths import RAW_DIR

DATE_COLS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


def _read(name: str, **kwargs) -> pd.DataFrame:
    path = RAW_DIR / name
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run `python pipelines/download_data.py` first."
        )
    return pd.read_csv(path, **kwargs)


def load_raw() -> dict[str, pd.DataFrame]:
    return {
        "orders": _read("olist_orders_dataset.csv", parse_dates=DATE_COLS),
        "items": _read("olist_order_items_dataset.csv"),
        "customers": _read("olist_customers_dataset.csv"),
        "sellers": _read("olist_sellers_dataset.csv"),
        "products": _read("olist_products_dataset.csv"),
        "payments": _read("olist_order_payments_dataset.csv"),
        "translation": _read("product_category_name_translation.csv"),
        "geolocation": _read("olist_geolocation_dataset.csv"),
    }


def category_label(name: str | float) -> str:
    if not isinstance(name, str) or not name:
        return "Uncategorized"
    return name.replace("_", " ").strip().title()


def build_order_facts(raw: dict[str, pd.DataFrame] | None = None) -> pd.DataFrame:
    raw = raw or load_raw()
    orders = raw["orders"].copy()
    items = raw["items"].copy()
    products = raw["products"].merge(raw["translation"], on="product_category_name", how="left")
    products["category"] = products["product_category_name_english"].map(category_label)
    products["volume_cm3"] = (
        products["product_length_cm"]
        * products["product_height_cm"]
        * products["product_width_cm"]
    )

    item_products = items.merge(
        products[["product_id", "category", "product_weight_g", "volume_cm3"]],
        on="product_id",
        how="left",
    )
    item_products["category"] = item_products["category"].fillna("Uncategorized")
    item_products["line_value"] = item_products["price"].fillna(0)

    # Primary seller and category are the ones carrying the most item value.
    ranked = item_products.sort_values(["order_id", "line_value"], ascending=[True, False])
    primary = ranked.groupby("order_id", as_index=False).first()[
        ["order_id", "seller_id", "category"]
    ]

    aggregates = item_products.groupby("order_id", as_index=False).agg(
        item_count=("order_item_id", "count"),
        seller_count=("seller_id", "nunique"),
        total_price=("price", "sum"),
        total_freight=("freight_value", "sum"),
        weight_g=("product_weight_g", "sum"),
        volume_cm3=("volume_cm3", "sum"),
    )

    payments = raw["payments"].groupby("order_id", as_index=False).agg(
        payment_value=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
    )

    facts = (
        orders.merge(aggregates, on="order_id", how="inner")
        .merge(primary, on="order_id", how="left")
        .merge(payments, on="order_id", how="left")
        .merge(
            raw["customers"][
                ["customer_id", "customer_zip_code_prefix", "customer_city", "customer_state"]
            ],
            on="customer_id",
            how="left",
        )
        .merge(
            raw["sellers"][["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"]],
            on="seller_id",
            how="left",
        )
    )

    centroids = zip_centroids(raw["geolocation"])
    facts = facts.merge(
        centroids.rename(columns={"zip": "customer_zip_code_prefix", "lat": "cust_lat", "lng": "cust_lng"}),
        on="customer_zip_code_prefix",
        how="left",
    ).merge(
        centroids.rename(columns={"zip": "seller_zip_code_prefix", "lat": "sell_lat", "lng": "sell_lng"}),
        on="seller_zip_code_prefix",
        how="left",
    )
    facts["distance_km"] = haversine_km(
        facts["cust_lat"].to_numpy(),
        facts["cust_lng"].to_numpy(),
        facts["sell_lat"].to_numpy(),
        facts["sell_lng"].to_numpy(),
    )
    facts.loc[facts[["cust_lat", "sell_lat"]].isna().any(axis=1), "distance_km"] = pd.NA

    facts["promised_days"] = (
        facts["order_estimated_delivery_date"] - facts["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    facts["purchase_hour"] = facts["order_purchase_timestamp"].dt.hour
    facts["purchase_dow"] = facts["order_purchase_timestamp"].dt.dayofweek
    facts["purchase_month"] = facts["order_purchase_timestamp"].dt.month
    facts["same_state"] = (
        facts["customer_state"].fillna("") == facts["seller_state"].fillna("")
    ).astype(int)
    facts["freight_ratio"] = facts["total_freight"] / facts["total_price"].clip(lower=1)
    facts["multi_seller"] = (facts["seller_count"] > 1).astype(int)

    labeled = (
        facts["order_status"].eq("delivered")
        & facts["order_delivered_customer_date"].notna()
        & facts["order_estimated_delivery_date"].notna()
    )
    facts["is_labeled"] = labeled
    facts["is_late"] = pd.NA
    facts.loc[labeled, "is_late"] = late_mask(facts.loc[labeled]).astype(int)
    facts["lead_time_days"] = (
        facts["order_delivered_customer_date"] - facts["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400
    return facts


def add_point_in_time_rates(facts: pd.DataFrame, prior_strength: float = 20.0) -> pd.DataFrame:
    """Attach seller, category, and state late rates known before each purchase.

    A historical delivery counts only when its customer-delivery timestamp is
    strictly earlier than the current order's purchase timestamp.
    """
    frame = facts.sort_values("order_purchase_timestamp").copy()
    history = frame.loc[
        frame["is_labeled"],
        [
            "order_id",
            "order_delivered_customer_date",
            "seller_id",
            "category",
            "customer_state",
            "is_late",
        ],
    ].copy()
    history["is_late"] = history["is_late"].astype(int)
    global_rate = float(history["is_late"].mean()) if len(history) else 0.08

    def attach(current: pd.DataFrame, group_col: str, prefix: str) -> pd.DataFrame:
        events = history.dropna(subset=[group_col]).sort_values("order_delivered_customer_date")
        events = events.assign(
            prior_orders=events.groupby(group_col).cumcount() + 1,
            prior_late=events.groupby(group_col)["is_late"].cumsum(),
        )
        left = current[["order_id", "order_purchase_timestamp", group_col]].sort_values(
            "order_purchase_timestamp"
        )
        right = events[
            [group_col, "order_delivered_customer_date", "prior_orders", "prior_late"]
        ].sort_values("order_delivered_customer_date")
        merged = pd.merge_asof(
            left,
            right,
            left_on="order_purchase_timestamp",
            right_on="order_delivered_customer_date",
            by=group_col,
            direction="backward",
            allow_exact_matches=False,
        )
        orders = merged["prior_orders"].fillna(0)
        late = merged["prior_late"].fillna(0)
        denom = orders + prior_strength
        rate = (late + prior_strength * global_rate) / denom.where(denom != 0, 1)
        rate = rate.where(denom != 0, global_rate)
        lookup = pd.DataFrame(
            {
                "order_id": merged["order_id"].to_numpy(),
                f"{prefix}_prior_orders": orders.to_numpy(),
                f"{prefix}_late_rate": rate.to_numpy(),
            }
        )
        return current.merge(lookup, on="order_id", how="left")

    frame = attach(frame, "seller_id", "seller")
    frame = attach(frame, "category", "category")
    frame = attach(frame, "customer_state", "state")
    frame["global_late_rate_prior"] = global_rate
    return frame
