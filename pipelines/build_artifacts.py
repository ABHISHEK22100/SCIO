"""Train SCIO models on Olist and write dashboard artifacts."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shap

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from scio.anomaly import delivery_alerts, demand_alerts, isolation_alerts
from scio.delivery import (
    FEATURE_COLUMNS,
    FEATURE_LABELS,
    TEST_END,
    TRAIN_END,
    VALID_END,
    evaluate_split,
    explain_row,
    modeling_frame,
    score_frame,
    split_frame,
    train_models,
)
from scio.demand import (
    FORWARD_WEEKS,
    HOLDOUT_WEEKS,
    TOP_CATEGORIES,
    add_demand_features,
    complete_weeks,
    evaluate_holdout,
    fit_demand_model,
    holt_forward,
    panel_for_categories,
    recursive_forecast,
    weekly_category_demand,
)
from scio.inventory import backtest_categories
from scio.kpis import late_rate, on_time_rate
from scio.paths import ARTIFACT_DIR, MODEL_DIR
from scio.prepare import add_point_in_time_rates, build_order_facts, category_label, load_raw

LAST_COMPLETE_WEEK = pd.Timestamp("2018-08-20")
DEMAND_START = pd.Timestamp("2017-01-02")
QUEUE_SIZE = 400


def _json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, default=_default))


def _default(value):
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if pd.isna(value):
        return None
    raise TypeError(type(value))


def _records(frame: pd.DataFrame) -> list[dict]:
    clean = frame.copy()
    for column in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[column]):
            clean[column] = clean[column].dt.strftime("%Y-%m-%d")
    return json.loads(clean.to_json(orient="records", date_format="iso"))


def build_demand(facts: pd.DataFrame, raw: dict) -> tuple[pd.DataFrame, dict]:
    products = raw["products"].merge(raw["translation"], on="product_category_name", how="left")
    products["category"] = products["product_category_name_english"].map(category_label)
    weekly = weekly_category_demand(facts, raw["items"], products)
    weekly = complete_weeks(weekly, LAST_COMPLETE_WEEK)
    weekly = weekly.loc[weekly["week"] >= DEMAND_START]
    totals = weekly.groupby("category")["units"].sum().sort_values(ascending=False)
    top = list(totals.head(TOP_CATEGORIES).index)
    weekly["category"] = np.where(weekly["category"].isin(top), weekly["category"], "Other")
    weekly = weekly.groupby(["week", "category"], as_index=False).agg(units=("units", "sum"), revenue=("revenue", "sum"))
    categories = top + (["Other"] if (weekly["category"] == "Other").any() else [])
    panel = panel_for_categories(weekly, categories)
    evaluation = evaluate_holdout(panel, HOLDOUT_WEEKS)

    featured = add_demand_features(panel)
    final_model = fit_demand_model(featured)
    selected = evaluation["metrics"]["selected"]
    if selected == "holt":
        forward = holt_forward(panel, FORWARD_WEEKS)
    elif selected == "xgboost":
        forward = recursive_forecast(final_model, featured, FORWARD_WEEKS)
    else:
        forward = _baseline_forward(panel, selected, FORWARD_WEEKS)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if selected == "xgboost":
        final_model.save_model(MODEL_DIR / "demand_xgboost.json")

    history = panel.copy()
    history["week"] = history["week"].dt.strftime("%Y-%m-%d")
    scored = evaluation["scored"].copy()
    selected_col = {
        "xgboost": "forecast",
        "holt": "holt",
        "moving_average_4": "moving_average_4",
        "moving_average_8": "moving_average_8",
        "seasonal_naive": "seasonal_naive",
    }[evaluation["metrics"]["selected"]]
    scored["selected_forecast"] = scored[selected_col]
    scored["week"] = pd.to_datetime(scored["week"]).dt.strftime("%Y-%m-%d")
    forward = forward.copy()
    forward["week"] = pd.to_datetime(forward["week"]).dt.strftime("%Y-%m-%d")

    marketplace = (
        panel.groupby("week", as_index=False)["units"].sum().sort_values("week")
    )
    payload = {
        "as_of": str(LAST_COMPLETE_WEEK.date()),
        "categories": categories,
        "metrics": evaluation["metrics"],
        "history": _records(history),
        "holdout": _records(scored),
        "forward": _records(forward),
        "marketplace_weekly_units": _records(marketplace),
    }
    return panel, payload


def _baseline_forward(panel: pd.DataFrame, selected: str, horizon: int) -> pd.DataFrame:
    rows = []
    window = 8 if selected == "moving_average_8" else 4
    for category, group in panel.groupby("category"):
        series = group.sort_values("week")
        units = series["units"].to_numpy(dtype=float)
        last = series["week"].iloc[-1]
        if selected == "seasonal_naive":
            values = [units[-52 + step] if len(units) >= 52 else units[-1] for step in range(horizon)]
        else:
            values = [float(np.mean(units[-window:]))] * horizon
        for step, value in enumerate(values, start=1):
            rows.append(
                {
                    "week": last + pd.Timedelta(days=7 * step),
                    "category": category,
                    "forecast": float(max(0.0, value)),
                    "horizon": step,
                }
            )
    return pd.DataFrame(rows)


def build_delivery(facts: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    frame = modeling_frame(facts)
    splits = split_frame(frame)
    bundle = train_models(splits)
    reports = {}
    for name, split in splits.items():
        evaluated = evaluate_split(name, split, bundle)
        evaluated.pop("scores")
        reports[name] = evaluated

    test = splits["test"].copy()
    test["late_probability"] = score_frame(test, bundle)
    test["flagged"] = test["late_probability"] >= bundle["threshold"]

    queue = test.sort_values("late_probability", ascending=False).head(QUEUE_SIZE).copy()
    shap_values = _queue_contributions(bundle, queue)
    explanations = []
    for idx, (_, row) in enumerate(queue.iterrows()):
        contrib = {FEATURE_COLUMNS[j]: float(shap_values[idx, j]) for j in range(len(FEATURE_COLUMNS))}
        values = {column: (None if pd.isna(row[column]) else float(row[column])) for column in FEATURE_COLUMNS}
        explanations.append(
            {
                "order_id": row["order_id"],
                "purchased_at": row["order_purchase_timestamp"].strftime("%Y-%m-%d"),
                "customer_state": row["customer_state"],
                "seller_state": row["seller_state"],
                "category": row["category"],
                "promised_days": round(float(row["promised_days"]), 1),
                "distance_km": None if pd.isna(row["distance_km"]) else round(float(row["distance_km"]), 1),
                "item_count": int(row["item_count"]),
                "order_value": round(float(row["total_price"]), 2),
                "late_probability": round(float(row["late_probability"]), 4),
                "flagged": bool(row["flagged"]),
                "actual_late": bool(int(row["is_late"])),
                "reasons": explain_row(values, contrib),
                "contributions": [
                    {
                        "feature": feature,
                        "label": FEATURE_LABELS[feature],
                        "value": None if pd.isna(row[feature]) else round(float(row[feature]), 3),
                        "contribution": round(contrib[feature], 4),
                    }
                    for feature in FEATURE_COLUMNS
                ],
            }
        )

    if bundle["selected"] in {"xgboost", "xgboost_monotone"}:
        bundle[bundle["selected"]].save_model(MODEL_DIR / f"delivery_{bundle['selected']}.json")
    monthly_rank = []
    test_month = test.assign(month=test["order_purchase_timestamp"].dt.to_period("M").astype(str))
    for month, group in test_month.groupby("month"):
        if group["is_late"].nunique() < 2:
            continue
        from sklearn.metrics import roc_auc_score
        monthly_rank.append(
            {
                "month": month,
                "orders": int(len(group)),
                "late_rate": float(group["is_late"].mean()),
                "median_promise_days": float(group["promised_days"].median()),
                "selected_roc_auc": float(roc_auc_score(group["is_late"], group["late_probability"])),
                "promise_rule_roc_auc": float(roc_auc_score(group["is_late"], -group["promised_days"])),
            }
        )
    states = sorted(test["customer_state"].dropna().unique().tolist())
    categories = sorted(test["category"].dropna().unique().tolist())
    payload = {
        "threshold": bundle["threshold"],
        "selected_model": bundle["selected"],
        "monthly_test_ranking": monthly_rank,
        "splits": {
            "train_end": str(TRAIN_END.date()),
            "validation_end": str(VALID_END.date()),
            "test_end": str(TEST_END.date()),
        },
        "metrics": reports,
        "features": [{"name": name, "label": FEATURE_LABELS[name]} for name in FEATURE_COLUMNS],
        "states": states,
        "categories": categories,
        "queue": explanations,
        "test_rows": int(len(test)),
        "test_flagged": int(test["flagged"].sum()),
        "test_flagged_late": int(((test["flagged"]) & (test["is_late"] == 1)).sum()),
    }
    return payload, test


def build_overview(facts: pd.DataFrame, demand_payload: dict, delivery_payload: dict, alerts: list[dict], restock: dict) -> dict:
    labeled = facts.loc[facts["is_labeled"]].copy()
    window = labeled.loc[
        (labeled["order_purchase_timestamp"] >= "2018-06-01")
        & (labeled["order_purchase_timestamp"] < "2018-09-01")
    ]
    monthly = (
        labeled.assign(month=labeled["order_purchase_timestamp"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)
        .agg(
            orders=("order_id", "count"),
            late_rate=("is_late", "mean"),
            revenue=("total_price", "sum"),
        )
    )
    monthly["late_rate"] = monthly["late_rate"].astype(float)
    recent_alerts = sorted(alerts, key=lambda row: row["week"], reverse=True)[:6]
    worst = restock["categories"][:4]
    selected_delay = delivery_payload["selected_model"]
    test_metrics = delivery_payload["metrics"]["test"]["models"][selected_delay]
    valid_metrics = delivery_payload["metrics"]["validation"]["models"][selected_delay]
    demand_metrics = demand_payload["metrics"]
    chosen = demand_metrics["selected"]
    august = labeled.loc[labeled["order_purchase_timestamp"].dt.to_period("M").astype(str).eq("2018-08")]
    august_promise = float(august["promised_days"].median()) if len(august) else float("nan")
    health = next((row for row in restock["categories"] if row["category"] == "Health Beauty"), restock["categories"][0])
    insight = (
        f"June–August closed {on_time_rate(window):.1%} on time, then August promises shortened to a median "
        f"{august_promise:.0f} days and the late rate rose to {late_rate(august):.1%}. "
        f"{health['category'].replace('Health Beauty', 'Health and beauty')} is the first restock review: holdout demand ran well above its earlier weekly average, "
        f"and the planning policy filled {health['fill_rate']:.1%} of those units."
    )
    return {
        "as_of": "2018-08-26",
        "snapshot_label": "Olist extract, complete weeks through 26 Aug 2018",
        "insight": insight,
        "kpis": {
            "orders": int(facts["order_id"].nunique()),
            "delivered_orders": int(labeled["order_id"].nunique()),
            "gmv_brl": round(float(facts["total_price"].sum()), 2),
            "on_time_rate": on_time_rate(labeled),
            "late_rate": late_rate(labeled),
            "recent_on_time_rate": on_time_rate(window),
            "recent_late_rate": late_rate(window),
            "recent_orders": int(len(window)),
        },
        "monthly": _records(monthly),
        "watch": recent_alerts,
        "restock_focus": worst,
        "model_notes": {
            "delivery_selected": selected_delay,
            "delivery_test_roc_auc": test_metrics["roc_auc"],
            "delivery_validation_roc_auc": valid_metrics["roc_auc"],
            "delivery_test_pr_auc": test_metrics["pr_auc"],
            "demand_selected": chosen,
            "demand_wape": demand_metrics[chosen]["wape"],
            "demand_baseline_wape": demand_metrics["seasonal_naive"]["wape"],
        },
    }


def build_copilot_corpus(overview: dict, delivery: dict, demand: dict, restock: dict, methods: dict) -> list[dict]:
    docs = [
        {
            "id": "overview",
            "title": "Marketplace snapshot",
            "text": overview["insight"]
            + f" Labeled delivered orders: {overview['kpis']['delivered_orders']}. "
            + f"Overall on-time rate: {overview['kpis']['on_time_rate']:.1%}. "
            + f"Overall late rate: {overview['kpis']['late_rate']:.1%}.",
        },
        {
            "id": "delivery-metrics",
            "title": "Delivery model holdout results",
            "text": json.dumps(delivery["metrics"]["test"], indent=2),
        },
        {
            "id": "demand-metrics",
            "title": "Demand forecast holdout results",
            "text": json.dumps(demand["metrics"], indent=2),
        },
        {
            "id": "restock",
            "title": "Restock backtest",
            "text": restock["assumption"] + " " + json.dumps(restock["summary"]),
        },
        {
            "id": "methods",
            "title": "Methods and limits",
            "text": methods["summary"],
        },
    ]
    for alert in overview["watch"]:
        docs.append({"id": alert["id"], "title": alert["title"], "text": alert["detail"]})
    for row in restock["categories"][:8]:
        docs.append(
            {
                "id": f"restock-{row['category']}",
                "title": f"Restock: {row['category']}",
                "text": (
                    f"{row['category']} recent weekly demand is {row['recent_weekly_demand']:.0f} units. "
                    f"Reorder point {row['reorder_point']:.0f}, safety stock {row['safety_stock']:.0f}. "
                    f"Holdout fill rate {row['fill_rate']:.1%} versus naive {row['naive_fill_rate']:.1%}."
                ),
            }
        )
    return docs


def _queue_contributions(bundle: dict, queue: pd.DataFrame) -> np.ndarray:
    selected = bundle["selected"]
    matrix = queue[FEATURE_COLUMNS]
    if selected in {"xgboost", "xgboost_monotone"}:
        explainer = shap.TreeExplainer(bundle[selected])
        values = explainer.shap_values(matrix)
        if isinstance(values, list):
            values = values[1]
        return np.asarray(values)
    if selected == "logistic":
        scaled = bundle["logistic"].named_steps["scale"].transform(matrix)
        coef = bundle["logistic"].named_steps["model"].coef_[0]
        return scaled * coef
    # Promise rule: the only driver is a shorter window.
    values = np.zeros((len(queue), len(FEATURE_COLUMNS)))
    values[:, FEATURE_COLUMNS.index("promised_days")] = -queue["promised_days"].to_numpy()
    return values


def main() -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    print("loading raw tables")
    raw = load_raw()
    print("building order facts")
    facts = build_order_facts(raw)
    print("attaching point-in-time rates")
    facts = add_point_in_time_rates(facts)
    print("facts", len(facts), "labeled", int(facts["is_labeled"].sum()))

    print("demand")
    panel, demand_payload = build_demand(facts, raw)
    print("demand metrics", json.dumps(demand_payload["metrics"], indent=2))

    print("delivery")
    delivery_payload, _test = build_delivery(facts)
    print("delivery test", json.dumps(delivery_payload["metrics"]["test"]["models"]["xgboost"], indent=2))

    print("anomalies")
    demand_alert_frame = demand_alerts(panel)
    late_alert_frame = delivery_alerts(facts)
    pattern_frame, pattern_summary = isolation_alerts(facts)
    alert_frames = [frame for frame in (demand_alert_frame, late_alert_frame, pattern_frame) if len(frame)]
    alerts = pd.concat(alert_frames, ignore_index=True) if alert_frames else pd.DataFrame()
    alert_records = _records(alerts) if len(alerts) else []
    anomaly_payload = {
        "alerts": sorted(alert_records, key=lambda row: (row["week"], row["score"]), reverse=True),
        "counts": {
            "demand": int(len(demand_alert_frame)),
            "delivery": int(len(late_alert_frame)),
            "pattern": int(len(pattern_frame)),
        },
        "isolation_forest": pattern_summary,
        "evaluation_note": (
            "Neither Olist nor the demand series has confirmed anomaly labels. "
            "The watchlist is scored with trailing robust baselines and Isolation Forest. "
            "Alert rates are descriptive."
        ),
    }

    print("restock")
    holdout_start = pd.Timestamp(demand_payload["metrics"]["holdout_start"])
    restock = backtest_categories(panel, holdout_start)
    # JSON-friendly rounding happens at read time; keep full floats here.

    methods = {
        "summary": (
            "SCIO is an operations desk for the public Olist Brazilian e-commerce dataset. "
            "Demand is weekly units by category. The delay model uses only fields available at purchase, "
            "including the promised delivery window, lane distance, and each seller's earlier late rate. "
            "History for those rates is restricted to deliveries completed before the order was placed. "
            "Train purchases end 30 Apr 2018, validation is May 2018, and the test window is June through August 2018. "
            "Inventory figures are a planning simulation: Olist does not publish stock on hand. "
            "Anomaly alerts have no ground-truth labels. "
            "Delay ranking is selected on May 2018 only. June–August is reported afterward, including the August shift when promised windows shortened."
        ),
        "author": "Abhishek Kumar",
        "data": {
            "name": "Brazilian E-Commerce Public Dataset by Olist",
            "license": "CC BY-NC-SA 4.0",
            "orders": int(raw["orders"]["order_id"].nunique()),
        },
        "limits": [
            "The snapshot ends in 2018 because that is where the public extract ends.",
            "Promised delivery date is treated as known at purchase, which matches the customer checkout promise.",
            "Delay probabilities are model scores, not calibrated guarantees.",
            "Restock recommendations depend on stated lead time and service level.",
            "Anomaly alerts are review candidates.",
        ],
    }

    overview = build_overview(facts, demand_payload, delivery_payload, alert_records, restock)
    corpus = build_copilot_corpus(overview, delivery_payload, demand_payload, restock, methods)

    _json(ARTIFACT_DIR / "overview.json", overview)
    _json(ARTIFACT_DIR / "demand.json", demand_payload)
    _json(ARTIFACT_DIR / "delivery.json", delivery_payload)
    _json(ARTIFACT_DIR / "anomalies.json", anomaly_payload)
    _json(ARTIFACT_DIR / "restock.json", restock)
    _json(ARTIFACT_DIR / "methods.json", methods)
    _json(ARTIFACT_DIR / "copilot_corpus.json", corpus)
    _json(
        ARTIFACT_DIR / "metrics.json",
        {
            "demand": demand_payload["metrics"],
            "delivery": delivery_payload["metrics"],
            "restock": restock["summary"],
            "anomalies": anomaly_payload["counts"],
            "overview_kpis": overview["kpis"],
        },
    )
    print("wrote artifacts to", ARTIFACT_DIR)
    print(overview["insight"])


if __name__ == "__main__":
    main()
