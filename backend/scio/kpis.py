"""Marketplace KPI calculations on labeled delivered orders."""

from __future__ import annotations

import pandas as pd


def late_mask(orders: pd.DataFrame) -> pd.Series:
    actual = pd.to_datetime(orders["order_delivered_customer_date"]).dt.normalize()
    promised = pd.to_datetime(orders["order_estimated_delivery_date"]).dt.normalize()
    return actual > promised


def eligible_delivered(orders: pd.DataFrame) -> pd.DataFrame:
    delivered = orders["order_status"].eq("delivered")
    actual = pd.to_datetime(orders["order_delivered_customer_date"], errors="coerce")
    promised = pd.to_datetime(orders["order_estimated_delivery_date"], errors="coerce")
    return orders.loc[delivered & actual.notna() & promised.notna()].copy()


def on_time_rate(orders: pd.DataFrame) -> float:
    eligible = eligible_delivered(orders)
    if eligible.empty:
        raise ValueError("No eligible delivered orders with valid dates.")
    return float((~late_mask(eligible)).mean())


def late_rate(orders: pd.DataFrame) -> float:
    return 1.0 - on_time_rate(orders)
