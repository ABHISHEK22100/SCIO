"""Delivery-delay model trained only on information available at purchase."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from scio.metrics import choose_threshold, classification_report

FEATURE_COLUMNS = [
    "promised_days",
    "item_count",
    "total_price",
    "total_freight",
    "freight_ratio",
    "weight_g",
    "volume_cm3",
    "distance_km",
    "same_state",
    "multi_seller",
    "purchase_hour",
    "purchase_dow",
    "purchase_month",
    "payment_installments",
    "seller_prior_orders",
    "seller_late_rate",
    "category_late_rate",
    "state_late_rate",
    "promise_gap",
]

TRAIN_END = pd.Timestamp("2018-05-01")
VALID_END = pd.Timestamp("2018-06-01")
TEST_END = pd.Timestamp("2018-09-01")

FEATURE_LABELS = {
    "promised_days": "Promised delivery window",
    "item_count": "Items in the order",
    "total_price": "Order value",
    "total_freight": "Freight charged",
    "freight_ratio": "Freight relative to price",
    "weight_g": "Parcel weight",
    "volume_cm3": "Parcel volume",
    "distance_km": "Customer–seller distance",
    "same_state": "Customer and seller in the same state",
    "multi_seller": "Order split across sellers",
    "purchase_hour": "Hour of purchase",
    "purchase_dow": "Day of week",
    "purchase_month": "Month of purchase",
    "payment_installments": "Payment installments",
    "seller_prior_orders": "Seller's completed deliveries so far",
    "seller_late_rate": "Seller's earlier late-delivery rate",
    "category_late_rate": "Category's earlier late-delivery rate",
    "state_late_rate": "Destination state's earlier late-delivery rate",
    "promise_gap": "Promise versus the recent marketplace median",
}


def add_promise_gap(frame: pd.DataFrame) -> pd.DataFrame:
    """Promise minus the trailing 28-day median, using only earlier purchase days."""
    out = frame.copy()
    day = out["order_purchase_timestamp"].dt.normalize()
    daily = out.groupby(day)["promised_days"].median().sort_index()
    trailing = daily.shift(1).rolling(28, min_periods=7).median()
    out["promise_gap"] = out["promised_days"] - day.map(trailing)
    return out


def modeling_frame(facts: pd.DataFrame) -> pd.DataFrame:
    frame = facts.loc[facts["is_labeled"]].copy()
    frame["is_late"] = frame["is_late"].astype(int)
    frame = add_promise_gap(frame)
    for column in FEATURE_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame[FEATURE_COLUMNS] = frame[FEATURE_COLUMNS].fillna(frame[FEATURE_COLUMNS].median(numeric_only=True))
    return frame


def split_frame(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    purchase = frame["order_purchase_timestamp"]
    return {
        "train": frame.loc[purchase < TRAIN_END].copy(),
        "validation": frame.loc[(purchase >= TRAIN_END) & (purchase < VALID_END)].copy(),
        "test": frame.loc[(purchase >= VALID_END) & (purchase < TEST_END)].copy(),
    }


def train_models(splits: dict[str, pd.DataFrame]) -> dict:
    x_train = splits["train"][FEATURE_COLUMNS]
    y_train = splits["train"]["is_late"].to_numpy()
    x_valid = splits["validation"][FEATURE_COLUMNS]
    y_valid = splits["validation"]["is_late"].to_numpy()

    prevalence = float(y_train.mean())
    logistic = Pipeline(
        [
            ("scale", StandardScaler()),
            ("model", LogisticRegression(max_iter=400, class_weight="balanced")),
        ]
    )
    logistic.fit(x_train, y_train)

    positive = max(int(y_train.sum()), 1)
    negative = max(int(len(y_train) - y_train.sum()), 1)
    xgb = XGBClassifier(
        n_estimators=240,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.85,
        colsample_bytree=0.85,
        min_child_weight=6,
        reg_lambda=1.2,
        objective="binary:logistic",
        eval_metric="aucpr",
        scale_pos_weight=negative / positive,
        n_jobs=2,
        random_state=42,
    )
    xgb.fit(x_train, y_train)

    monotone = {column: 0 for column in FEATURE_COLUMNS}
    monotone["promised_days"] = -1
    monotone["promise_gap"] = -1
    xgb_mono = XGBClassifier(
        n_estimators=240,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.85,
        colsample_bytree=0.85,
        min_child_weight=6,
        reg_lambda=1.2,
        objective="binary:logistic",
        eval_metric="aucpr",
        monotone_constraints=tuple(monotone[column] for column in FEATURE_COLUMNS),
        n_jobs=2,
        random_state=42,
    )
    xgb_mono.fit(x_train, y_train)

    valid_scores = {
        "majority": np.full(len(y_valid), prevalence),
        "promised_window": _promised_scores(splits["validation"]),
        "logistic": logistic.predict_proba(x_valid)[:, 1],
        "xgboost": xgb.predict_proba(x_valid)[:, 1],
        "xgboost_monotone": xgb_mono.predict_proba(x_valid)[:, 1],
    }
    # Select on validation PR-AUC. Test labels are not consulted.
    ranked = sorted(
        ("logistic", "xgboost", "xgboost_monotone", "promised_window"),
        key=lambda name: (
            classification_report(y_valid, valid_scores[name], 0.5)["pr_auc"],
            classification_report(y_valid, valid_scores[name], 0.5)["roc_auc"],
        ),
        reverse=True,
    )
    selected = ranked[0]
    threshold = choose_threshold(y_valid, valid_scores[selected])
    return {
        "logistic": logistic,
        "xgboost": xgb,
        "xgboost_monotone": xgb_mono,
        "selected": selected,
        "threshold": threshold,
        "prevalence_train": prevalence,
        "validation_scores": valid_scores,
    }


def score_frame(frame: pd.DataFrame, bundle: dict, model_name: str | None = None) -> np.ndarray:
    name = model_name or bundle["selected"]
    if name == "promised_window":
        return _promised_scores(frame)
    if name == "majority":
        return np.full(len(frame), bundle["prevalence_train"])
    model = bundle[name]
    return model.predict_proba(frame[FEATURE_COLUMNS])[:, 1]


def _promised_scores(frame: pd.DataFrame) -> np.ndarray:
    # Shorter promises are riskier. Map days onto a 0-1 score with a stable scale.
    days = frame["promised_days"].to_numpy(dtype=float)
    return 1.0 / (1.0 + np.exp((days - 18.0) / 4.0))


def evaluate_split(name: str, frame: pd.DataFrame, bundle: dict) -> dict:
    y = frame["is_late"].to_numpy()
    x = frame[FEATURE_COLUMNS]
    scores = {
        "majority": np.full(len(frame), bundle["prevalence_train"]),
        "promised_window": _promised_scores(frame),
        "logistic": bundle["logistic"].predict_proba(x)[:, 1],
        "xgboost": bundle["xgboost"].predict_proba(x)[:, 1],
        "xgboost_monotone": bundle["xgboost_monotone"].predict_proba(x)[:, 1],
    }
    report = {
        "split": name,
        "rows": int(len(frame)),
        "late_rate": float(y.mean()),
        "selected": bundle["selected"],
        "models": {},
    }
    for model_name, model_scores in scores.items():
        threshold = bundle["threshold"] if model_name == bundle["selected"] else 0.5
        if model_name == "majority":
            threshold = 1.1  # never alerts; ranking metrics still defined
        report["models"][model_name] = classification_report(y, model_scores, threshold)
        report["models"][model_name]["threshold"] = float(threshold)
    selected_scores = scores[bundle["selected"]]
    order = np.argsort(-selected_scores)
    top = max(int(round(0.10 * len(y))), 1)
    top_rate = float(y[order[:top]].mean())
    report["selected_top_decile_late_rate"] = top_rate
    report["selected_top_decile_lift"] = float(top_rate / y.mean()) if y.mean() else None
    report["scores"] = scores
    return report


def explain_row(feature_values: dict, contributions: dict, limit: int = 3) -> list[dict]:
    ranked = sorted(contributions.items(), key=lambda item: item[1], reverse=True)
    reasons = []
    for feature, value in ranked:
        if value <= 0:
            continue
        reasons.append(
            {
                "feature": feature,
                "label": FEATURE_LABELS.get(feature, feature),
                "contribution": round(float(value), 4),
                "text": reason_text(feature, feature_values.get(feature), float(value)),
            }
        )
        if len(reasons) >= limit:
            break
    if not reasons:
        reasons.append(
            {
                "feature": "baseline",
                "label": "No strong risk driver",
                "contribution": 0.0,
                "text": "No single checkout factor pushed this order clearly above the usual late-delivery risk.",
            }
        )
    return reasons


def reason_text(feature: str, value, contribution: float) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return f"{FEATURE_LABELS.get(feature, feature)} raised the late-delivery score."
    if feature == "promised_days":
        return f"The promised delivery window is {float(value):.0f} days."
    if feature == "distance_km":
        return f"The customer is about {float(value):.0f} km from the seller."
    if feature == "same_state":
        if float(value) < 0.5:
            return "The customer and seller are in different states."
        return "Same-state shipping still contributed to the score for this order."
    if feature == "seller_late_rate":
        return f"This seller's earlier deliveries were late {float(value):.0%} of the time."
    if feature == "state_late_rate":
        return f"Earlier orders to this state were late {float(value):.0%} of the time."
    if feature == "category_late_rate":
        return f"This category's earlier deliveries were late {float(value):.0%} of the time."
    if feature == "freight_ratio":
        return f"Freight is {float(value):.0%} of the item price."
    if feature == "total_freight":
        return f"Freight charged is R$ {float(value):.0f}."
    if feature == "weight_g":
        return f"The parcel weighs about {float(value)/1000:.1f} kg."
    if feature == "multi_seller" and float(value) >= 0.5:
        return "The order is split across more than one seller."
    if feature == "item_count":
        return f"The order contains {int(value)} items."
    if feature == "promise_gap":
        if float(value) < 0:
            return f"The promise is {abs(float(value)):.0f} days shorter than the recent marketplace median."
        return "The promise is longer than the recent marketplace median, yet it still raised this score."
    if feature == "purchase_month":
        return f"Purchase month {int(value)} has been associated with higher delay risk in this model."
    label = FEATURE_LABELS.get(feature, feature)
    return f"{label} ({_fmt(value)}) raised the late-delivery score."


def _fmt(value) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if abs(number) >= 100:
        return f"{number:.0f}"
    return f"{number:.2f}"
