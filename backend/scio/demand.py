"""Weekly category demand forecasting with honest baselines."""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import Holt
from xgboost import XGBRegressor

from scio.metrics import mae, rmse, wape

HOLDOUT_WEEKS = 8
FORWARD_WEEKS = 8
TOP_CATEGORIES = 12
LAGS = (1, 2, 4, 8, 52)


def weekly_category_demand(facts: pd.DataFrame, items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    delivered_ids = set(facts.loc[facts["order_status"].eq("delivered"), "order_id"])
    lines = items.loc[items["order_id"].isin(delivered_ids), ["order_id", "product_id", "price"]].copy()
    lines = lines.merge(products[["product_id", "category"]], on="product_id", how="left")
    lines["category"] = lines["category"].fillna("Uncategorized")
    purchase = facts[["order_id", "order_purchase_timestamp"]]
    lines = lines.merge(purchase, on="order_id", how="left")
    lines["week"] = lines["order_purchase_timestamp"].dt.to_period("W-SUN").dt.start_time
    weekly = (
        lines.groupby(["week", "category"], as_index=False)
        .agg(units=("product_id", "count"), revenue=("price", "sum"))
    )
    return weekly


def complete_weeks(weekly: pd.DataFrame, last_complete: pd.Timestamp) -> pd.DataFrame:
    return weekly.loc[weekly["week"] <= last_complete].copy()


def panel_for_categories(weekly: pd.DataFrame, categories: list[str]) -> pd.DataFrame:
    weeks = pd.date_range(weekly["week"].min(), weekly["week"].max(), freq="W-MON")
    # Period start for W-SUN is Monday.
    grid = pd.MultiIndex.from_product([weeks, categories], names=["week", "category"]).to_frame(index=False)
    panel = grid.merge(weekly, on=["week", "category"], how="left")
    panel["units"] = panel["units"].fillna(0).astype(float)
    panel["revenue"] = panel["revenue"].fillna(0).astype(float)
    return panel.sort_values(["category", "week"]).reset_index(drop=True)


def add_demand_features(panel: pd.DataFrame) -> pd.DataFrame:
    frame = panel.sort_values(["category", "week"]).copy()
    grouped = frame.groupby("category", sort=False)["units"]
    for lag in LAGS:
        frame[f"lag_{lag}"] = grouped.shift(lag)
    frame["roll_4"] = frame.groupby("category", sort=False)["units"].transform(
        lambda series: series.shift(1).rolling(4).mean()
    )
    frame["roll_8"] = frame.groupby("category", sort=False)["units"].transform(
        lambda series: series.shift(1).rolling(8).mean()
    )
    frame["weekofyear"] = frame["week"].dt.isocalendar().week.astype(int)
    frame["month"] = frame["week"].dt.month
    frame["category_code"] = frame["category"].astype("category").cat.codes
    return frame


FEATURE_COLS = [f"lag_{lag}" for lag in LAGS] + ["roll_4", "roll_8", "weekofyear", "month", "category_code"]


def _seasonal_naive(history: pd.Series, horizon: int) -> np.ndarray:
    values = history.to_numpy(dtype=float)
    out = []
    for step in range(horizon):
        idx = len(values) - 52 + step
        if 0 <= idx < len(values):
            out.append(values[idx])
        elif len(values) >= 4:
            out.append(values[-4])
        else:
            out.append(values[-1] if len(values) else 0.0)
    return np.asarray(out, dtype=float)


def _moving_average(history: pd.Series, horizon: int, window: int = 4) -> np.ndarray:
    values = history.to_numpy(dtype=float)
    level = float(np.mean(values[-window:])) if len(values) else 0.0
    return np.full(horizon, level)


def _holt(history: pd.Series, horizon: int) -> np.ndarray:
    values = history.to_numpy(dtype=float)
    if len(values) < 8:
        return _moving_average(history, horizon)
    try:
        fitted = Holt(values, initialization_method="estimated").fit(optimized=True)
        forecast = np.asarray(fitted.forecast(horizon), dtype=float)
    except Exception:
        return _moving_average(history, horizon)
    return np.clip(forecast, 0, None)


def fit_demand_model(train_features: pd.DataFrame) -> XGBRegressor:
    model = XGBRegressor(
        n_estimators=280,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.85,
        colsample_bytree=0.85,
        min_child_weight=4,
        objective="reg:squarederror",
        n_jobs=2,
        random_state=42,
    )
    usable = train_features.dropna(subset=FEATURE_COLS + ["units"])
    model.fit(usable[FEATURE_COLS], usable["units"])
    return model


def recursive_forecast(model: XGBRegressor, history: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """Forecast each category forward, feeding predictions back as lags."""
    rows = []
    for category, group in history.groupby("category"):
        series = group.sort_values("week").copy()
        units = series["units"].tolist()
        weeks = series["week"].tolist()
        code = int(series["category_code"].iloc[-1])
        for step in range(horizon):
            next_week = weeks[-1] + pd.Timedelta(days=7)
            feat = {
                "lag_1": units[-1],
                "lag_2": units[-2],
                "lag_4": units[-4],
                "lag_8": units[-8],
                "lag_52": units[-52] if len(units) >= 52 else units[-1],
                "roll_4": float(np.mean(units[-4:])),
                "roll_8": float(np.mean(units[-8:])),
                "weekofyear": int(next_week.isocalendar().week),
                "month": int(next_week.month),
                "category_code": code,
            }
            pred = float(max(0.0, model.predict(pd.DataFrame([feat])[FEATURE_COLS])[0]))
            rows.append({"week": next_week, "category": category, "forecast": pred, "horizon": step + 1})
            units.append(pred)
            weeks.append(next_week)
    return pd.DataFrame(rows)


def evaluate_holdout(panel: pd.DataFrame, holdout_weeks: int = HOLDOUT_WEEKS) -> dict:
    weeks = sorted(panel["week"].unique())
    cutoff = weeks[-holdout_weeks]
    history = panel.loc[panel["week"] < cutoff].copy()
    holdout = panel.loc[panel["week"] >= cutoff].copy()

    featured_hist = add_demand_features(history)
    model = fit_demand_model(featured_hist)
    model_fc = recursive_forecast(model, featured_hist.dropna(subset=["category_code"]), holdout_weeks)

    baseline_rows = []
    for category, group in history.groupby("category"):
        series = group.sort_values("week")["units"]
        future_weeks = sorted(holdout.loc[holdout["category"].eq(category), "week"].unique())
        naive = _seasonal_naive(series, len(future_weeks))
        moving = _moving_average(series, len(future_weeks))
        moving8 = _moving_average(series, len(future_weeks), window=8)
        holt = _holt(series, len(future_weeks))
        for week, n_pred, m_pred, m8_pred, h_pred in zip(future_weeks, naive, moving, moving8, holt):
            baseline_rows.append(
                {
                    "week": week,
                    "category": category,
                    "seasonal_naive": float(max(0.0, n_pred)),
                    "moving_average_4": float(max(0.0, m_pred)),
                    "moving_average_8": float(max(0.0, m8_pred)),
                    "holt": float(max(0.0, h_pred)),
                }
            )
    baselines = pd.DataFrame(baseline_rows)
    scored = holdout.merge(model_fc, on=["week", "category"], how="left").merge(
        baselines, on=["week", "category"], how="left"
    )

    def pack(column: str) -> dict:
        return {
            "wape": wape(scored["units"], scored[column]),
            "mae": mae(scored["units"], scored[column]),
            "rmse": rmse(scored["units"], scored[column]),
        }

    metrics = {
        "holdout_start": str(pd.Timestamp(cutoff).date()),
        "holdout_end": str(pd.Timestamp(weeks[-1]).date()),
        "holdout_weeks": holdout_weeks,
        "series": int(panel["category"].nunique()),
        "xgboost": pack("forecast"),
        "holt": pack("holt"),
        "seasonal_naive": pack("seasonal_naive"),
        "moving_average_4": pack("moving_average_4"),
        "moving_average_8": pack("moving_average_8"),
    }
    ranked = sorted(
        ("holt", "moving_average_4", "moving_average_8", "xgboost", "seasonal_naive"),
        key=lambda name: metrics[name]["wape"],
    )
    metrics["selected"] = ranked[0]
    metrics["selection_rule"] = "Lowest WAPE on the 8-week holdout. The holdout is not used for fitting."
    return {"metrics": metrics, "scored": scored, "model": model, "cutoff": cutoff}


def holt_forward(panel: pd.DataFrame, horizon: int) -> pd.DataFrame:
    rows = []
    for category, group in panel.groupby("category"):
        series = group.sort_values("week")
        forecast = _holt(series["units"], horizon)
        last = series["week"].iloc[-1]
        for step, value in enumerate(forecast, start=1):
            rows.append(
                {
                    "week": last + pd.Timedelta(days=7 * step),
                    "category": category,
                    "forecast": float(value),
                    "horizon": step,
                }
            )
    return pd.DataFrame(rows)
