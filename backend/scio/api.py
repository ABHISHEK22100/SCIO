"""FastAPI application for the SCIO operations desk."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from scio import store
from scio.copilot import answer
from scio.inventory import backtest_categories
import pandas as pd

app = FastAPI(title="SCIO", version="2.0.0", description="Supply Chain Intelligence & Optimization")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class CopilotRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class ScenarioRequest(BaseModel):
    lead_weeks: int = Field(default=2, ge=1, le=6)
    service_level: float = Field(default=0.95, ge=0.8, le=0.99)
    demand_shock: float = Field(default=0.0, ge=-0.3, le=0.5)


def _panel() -> pd.DataFrame:
    history = pd.DataFrame(store.demand()["history"])
    history["week"] = pd.to_datetime(history["week"])
    return history


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok" if store.artifact_ready() else "missing_artifacts", "author": "Abhishek Kumar"}


@app.get("/api/overview")
def get_overview() -> dict:
    return store.overview()


@app.get("/api/demand")
def get_demand(category: str | None = None) -> dict:
    payload = store.demand()
    chosen = category or payload["categories"][0]
    if chosen not in payload["categories"]:
        raise HTTPException(status_code=404, detail="Unknown category")
    history = [row for row in payload["history"] if row["category"] == chosen]
    holdout = [row for row in payload["holdout"] if row["category"] == chosen]
    forward = [row for row in payload["forward"] if row["category"] == chosen]
    return {
        "category": chosen,
        "categories": payload["categories"],
        "as_of": payload["as_of"],
        "metrics": payload["metrics"],
        "history": history,
        "holdout": holdout,
        "forward": forward,
    }


@app.get("/api/deliveries")
def list_deliveries(
    state: str | None = None,
    category: str | None = None,
    flagged_only: bool = False,
    limit: int = Query(default=40, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict:
    payload = store.delivery()
    rows = payload["queue"]
    if state:
        rows = [row for row in rows if row["customer_state"] == state]
    if category:
        rows = [row for row in rows if row["category"] == category]
    if flagged_only:
        rows = [row for row in rows if row["flagged"]]
    slim = []
    for row in rows[offset : offset + limit]:
        slim.append({key: row[key] for key in row if key != "contributions"})
    return {
        "total": len(rows),
        "threshold": payload["threshold"],
        "selected_model": payload["selected_model"],
        "states": payload["states"],
        "categories": payload["categories"],
        "metrics": {
            "validation": payload["metrics"]["validation"],
            "test": payload["metrics"]["test"],
        },
        "monthly_test_ranking": payload["monthly_test_ranking"],
        "orders": slim,
    }


@app.get("/api/deliveries/{order_id}")
def get_delivery(order_id: str) -> dict:
    for row in store.delivery()["queue"]:
        if row["order_id"] == order_id:
            return row
    raise HTTPException(status_code=404, detail="Order is not in the review queue")


@app.get("/api/anomalies")
def get_anomalies(kind: str | None = None) -> dict:
    payload = store.anomalies()
    alerts = payload["alerts"]
    if kind:
        alerts = [row for row in alerts if row["kind"] == kind]
    return {**payload, "alerts": alerts}


@app.get("/api/restock")
def get_restock() -> dict:
    return store.restock()


@app.post("/api/restock/scenario")
def restock_scenario(body: ScenarioRequest) -> dict:
    demand = store.demand()
    holdout_start = pd.Timestamp(demand["metrics"]["holdout_start"])
    return backtest_categories(
        _panel(),
        holdout_start,
        lead_weeks=body.lead_weeks,
        service_level=body.service_level,
        demand_shock=body.demand_shock,
    )


@app.get("/api/methods")
def get_methods() -> dict:
    return {
        "methods": store.methods(),
        "metrics": store.metrics(),
        "delivery_features": store.delivery()["features"],
        "delivery_splits": store.delivery()["splits"],
        "selected_delay_model": store.delivery()["selected_model"],
        "monthly_test_ranking": store.delivery()["monthly_test_ranking"],
    }


@app.post("/api/copilot")
def copilot(body: CopilotRequest) -> dict:
    return answer(body.question)
