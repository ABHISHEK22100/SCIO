"""Unsupervised watchlist over weekly demand and delivery performance."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler


def _mad_z(values: pd.Series) -> pd.Series:
    median = values.median()
    mad = (values - median).abs().median()
    if mad == 0 or np.isnan(mad):
        return pd.Series(np.zeros(len(values)), index=values.index)
    return 0.6745 * (values - median) / mad


def demand_alerts(panel: pd.DataFrame, z_cut: float = 3.5) -> pd.DataFrame:
    rows = []
    for category, group in panel.groupby("category"):
        series = group.sort_values("week").copy()
        baseline = series["units"].shift(1).rolling(8, min_periods=6).median()
        residual = series["units"] - baseline
        z = _mad_z(residual.dropna())
        series = series.join(z.rename("z"))
        series["baseline"] = baseline
        flagged = series.loc[series["z"].abs() >= z_cut]
        for record in flagged.itertuples(index=False):
            direction = "spike" if record.units > record.baseline else "drop"
            rows.append(
                {
                    "id": f"demand-{category}-{pd.Timestamp(record.week).date()}",
                    "kind": "demand",
                    "severity": "high" if abs(record.z) >= 5 else "medium",
                    "week": str(pd.Timestamp(record.week).date()),
                    "entity": category,
                    "title": f"{category} demand {direction}",
                    "detail": (
                        f"{category} sold {record.units:.0f} units in the week of "
                        f"{pd.Timestamp(record.week).date()}, against a trailing median of "
                        f"{record.baseline:.0f}."
                    ),
                    "score": round(float(abs(record.z)), 2),
                    "metric": float(record.units),
                    "baseline": float(record.baseline) if pd.notna(record.baseline) else None,
                }
            )
    return pd.DataFrame(rows)


def delivery_alerts(facts: pd.DataFrame, z_cut: float = 3.0) -> pd.DataFrame:
    labeled = facts.loc[facts["is_labeled"]].copy()
    labeled["week"] = labeled["order_purchase_timestamp"].dt.to_period("W-SUN").dt.start_time
    labeled["is_late"] = labeled["is_late"].astype(int)
    weekly = labeled.groupby("week", as_index=False).agg(
        orders=("order_id", "count"),
        late_rate=("is_late", "mean"),
    )
    weekly = weekly.loc[weekly["orders"] >= 200].copy()
    weekly["baseline"] = weekly["late_rate"].shift(1).rolling(8, min_periods=6).median()
    residual = weekly["late_rate"] - weekly["baseline"]
    weekly["z"] = np.nan
    valid = residual.dropna()
    weekly.loc[valid.index, "z"] = _mad_z(valid)
    rows = []
    for record in weekly.loc[weekly["z"] >= z_cut].itertuples(index=False):
        rows.append(
            {
                "id": f"late-{pd.Timestamp(record.week).date()}",
                "kind": "delivery",
                "severity": "high" if record.z >= 4.5 else "medium",
                "week": str(pd.Timestamp(record.week).date()),
                "entity": "Marketplace",
                "title": "Late-delivery rate jumped",
                "detail": (
                    f"Late deliveries reached {record.late_rate:.1%} in the week of "
                    f"{pd.Timestamp(record.week).date()}, against a trailing median of "
                    f"{record.baseline:.1%}."
                ),
                "score": round(float(record.z), 2),
                "metric": float(record.late_rate),
                "baseline": float(record.baseline),
            }
        )
    return pd.DataFrame(rows)


def isolation_alerts(facts: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    labeled = facts.loc[facts["is_labeled"]].copy()
    labeled["week"] = labeled["order_purchase_timestamp"].dt.to_period("W-SUN").dt.start_time
    labeled["is_late"] = labeled["is_late"].astype(int)
    weekly = labeled.groupby("week", as_index=False).agg(
        orders=("order_id", "count"),
        late_rate=("is_late", "mean"),
        freight=("total_freight", "mean"),
        distance=("distance_km", "median"),
        revenue=("total_price", "sum"),
    )
    weekly = weekly.loc[weekly["orders"] >= 200].reset_index(drop=True)
    features = ["orders", "late_rate", "freight", "distance", "revenue"]
    matrix = weekly[features].fillna(weekly[features].median())
    scaler = RobustScaler()
    scaled = scaler.fit_transform(matrix)
    model = IsolationForest(
        n_estimators=200,
        contamination=0.06,
        random_state=42,
        n_jobs=2,
    )
    model.fit(scaled)
    weekly["score"] = -model.score_samples(scaled)
    cutoff = float(np.quantile(weekly["score"], 0.94))
    flagged = weekly.loc[weekly["score"] >= cutoff]
    rows = []
    for record in flagged.itertuples(index=False):
        rows.append(
            {
                "id": f"iforest-{pd.Timestamp(record.week).date()}",
                "kind": "pattern",
                "severity": "medium",
                "week": str(pd.Timestamp(record.week).date()),
                "entity": "Marketplace",
                "title": "Unusual operating week",
                "detail": (
                    f"The week of {pd.Timestamp(record.week).date()} sits apart from typical weeks "
                    f"on volume, late rate, freight, and distance "
                    f"({record.orders:.0f} orders, {record.late_rate:.1%} late)."
                ),
                "score": round(float(record.score), 3),
                "metric": float(record.late_rate),
                "baseline": float(weekly["late_rate"].median()),
            }
        )
    summary = {
        "weeks_scored": int(len(weekly)),
        "alerts": int(len(flagged)),
        "contamination_target": 0.06,
        "features": features,
        "note": "Isolation Forest has no ground-truth labels. Alerts are review candidates, not confirmed incidents.",
    }
    return pd.DataFrame(rows), summary
