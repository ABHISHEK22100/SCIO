"""Replenishment planning on observed category demand.

Olist does not publish warehouse stock. Policies below are a planning
simulation driven by real weekly demand, with stated lead-time and
service-level assumptions.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy.stats import norm

DEFAULT_LEAD_WEEKS = 2
DEFAULT_SERVICE = 0.95
HOLDING_NOTE = "On-hand stock is initialized, not observed."


def policy_for_series(units: np.ndarray, lead_weeks: int, service_level: float) -> dict:
    history = np.asarray(units, dtype=float)
    mean = float(history.mean()) if len(history) else 0.0
    std = float(history.std(ddof=1)) if len(history) > 1 else 0.0
    z = float(norm.ppf(service_level))
    safety = max(0.0, z * std * math.sqrt(max(lead_weeks, 1)))
    reorder_point = mean * lead_weeks + safety
    # Cover lead time plus two review weeks.
    order_up_to = mean * (lead_weeks + 2) + safety
    return {
        "mean_weekly_demand": mean,
        "demand_std": std,
        "safety_stock": safety,
        "reorder_point": reorder_point,
        "order_up_to": order_up_to,
    }


def simulate_series(
    demand: np.ndarray,
    lead_weeks: int,
    service_level: float,
    policy_history: np.ndarray | None = None,
) -> dict:
    demand = np.asarray(demand, dtype=float)
    history = np.asarray(policy_history if policy_history is not None else demand, dtype=float)
    policy = policy_for_series(history, lead_weeks, service_level)
    on_hand = policy["mean_weekly_demand"] * (lead_weeks + 2)
    pipeline = [0.0] * max(lead_weeks, 1)
    fulfilled = 0.0
    unmet = 0.0
    stockout_weeks = 0
    orders = 0
    inventory_sum = 0.0
    path = []
    for week_demand in demand:
        arrival = pipeline.pop(0)
        on_hand += arrival
        shipped = min(on_hand, week_demand)
        on_hand -= shipped
        short = week_demand - shipped
        fulfilled += shipped
        unmet += short
        if short > 1e-9:
            stockout_weeks += 1
        inventory_position = on_hand + sum(pipeline)
        placed = 0.0
        if inventory_position <= policy["reorder_point"]:
            placed = max(0.0, policy["order_up_to"] - inventory_position)
            if placed > 0:
                orders += 1
        pipeline.append(placed)
        inventory_sum += on_hand
        path.append(
            {
                "demand": float(week_demand),
                "fulfilled": float(shipped),
                "unmet": float(short),
                "on_hand": float(on_hand),
                "order_qty": float(placed),
            }
        )
    total = float(demand.sum())
    return {
        "policy": policy,
        "fill_rate": float(fulfilled / total) if total else 1.0,
        "unmet_units": float(unmet),
        "fulfilled_units": float(fulfilled),
        "demand_units": total,
        "stockout_weeks": int(stockout_weeks),
        "orders_placed": int(orders),
        "avg_on_hand": float(inventory_sum / len(demand)) if len(demand) else 0.0,
        "path": path,
    }


def naive_series(demand: np.ndarray, lead_weeks: int) -> dict:
    """Order last week's demand, arriving after the lead time."""
    demand = np.asarray(demand, dtype=float)
    on_hand = float(demand.mean() * (lead_weeks + 2)) if len(demand) else 0.0
    pipeline = [0.0] * max(lead_weeks, 1)
    fulfilled = 0.0
    unmet = 0.0
    stockout_weeks = 0
    inventory_sum = 0.0
    last = float(demand[0]) if len(demand) else 0.0
    for week_demand in demand:
        arrival = pipeline.pop(0)
        on_hand += arrival
        shipped = min(on_hand, week_demand)
        on_hand -= shipped
        short = week_demand - shipped
        fulfilled += shipped
        unmet += short
        if short > 1e-9:
            stockout_weeks += 1
        pipeline.append(last)
        last = float(week_demand)
        inventory_sum += on_hand
    total = float(demand.sum())
    return {
        "fill_rate": float(fulfilled / total) if total else 1.0,
        "unmet_units": float(unmet),
        "stockout_weeks": int(stockout_weeks),
        "avg_on_hand": float(inventory_sum / len(demand)) if len(demand) else 0.0,
    }


def backtest_categories(
    panel: pd.DataFrame,
    holdout_start: pd.Timestamp,
    lead_weeks: int = DEFAULT_LEAD_WEEKS,
    service_level: float = DEFAULT_SERVICE,
    demand_shock: float = 0.0,
) -> dict:
    rows = []
    for category, group in panel.groupby("category"):
        series = group.sort_values("week")
        history = series.loc[series["week"] < holdout_start, "units"].to_numpy(dtype=float)
        holdout = series.loc[series["week"] >= holdout_start, "units"].to_numpy(dtype=float)
        if len(history) < 12 or len(holdout) == 0:
            continue
        shocked = holdout * (1.0 + demand_shock)
        planned = simulate_series(shocked, lead_weeks, service_level, policy_history=history)
        naive = naive_series(shocked, lead_weeks)
        recent = float(history[-8:].mean())
        rows.append(
            {
                "category": category,
                "recent_weekly_demand": recent,
                "reorder_point": planned["policy"]["reorder_point"],
                "safety_stock": planned["policy"]["safety_stock"],
                "order_up_to": planned["policy"]["order_up_to"],
                "fill_rate": planned["fill_rate"],
                "naive_fill_rate": naive["fill_rate"],
                "unmet_units": planned["unmet_units"],
                "naive_unmet_units": naive["unmet_units"],
                "stockout_weeks": planned["stockout_weeks"],
                "avg_on_hand": planned["avg_on_hand"],
                "naive_avg_on_hand": naive["avg_on_hand"],
                "holdout_units": float(shocked.sum()),
            }
        )
    table = pd.DataFrame(rows).sort_values("unmet_units", ascending=False)
    demand_units = float(table["holdout_units"].sum()) if len(table) else 0.0
    unmet = float(table["unmet_units"].sum()) if len(table) else 0.0
    naive_unmet = float(table["naive_unmet_units"].sum()) if len(table) else 0.0
    fulfilled = demand_units - unmet
    naive_fulfilled = demand_units - naive_unmet
    return {
        "lead_weeks": lead_weeks,
        "service_level": service_level,
        "demand_shock": demand_shock,
        "categories": table.to_dict(orient="records"),
        "summary": {
            "fill_rate": float(fulfilled / demand_units) if demand_units else 1.0,
            "naive_fill_rate": float(naive_fulfilled / demand_units) if demand_units else 1.0,
            "unmet_units": unmet,
            "naive_unmet_units": naive_unmet,
            "demand_units": demand_units,
            "avg_on_hand": float(table["avg_on_hand"].mean()) if len(table) else 0.0,
            "naive_avg_on_hand": float(table["naive_avg_on_hand"].mean()) if len(table) else 0.0,
            "categories": int(len(table)),
        },
        "assumption": (
            "Olist has no warehouse inventory. This backtest starts each category with "
            "a stated opening stock and replays observed holdout demand under a reorder policy."
        ),
    }
