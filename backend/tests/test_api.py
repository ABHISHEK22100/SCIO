from fastapi.testclient import TestClient

from scio.api import app
from scio.store import artifact_ready

client = TestClient(app)


def test_health_reports_author():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["author"] == "Abhishek Kumar"


def test_overview_opens_with_measured_kpis():
    if not artifact_ready():
        return
    response = client.get("/api/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["kpis"]["delivered_orders"] > 90000
    assert 0.9 < body["kpis"]["on_time_rate"] < 0.96
    assert "insight" in body and len(body["insight"]) > 40


def test_demand_category_payload():
    if not artifact_ready():
        return
    response = client.get("/api/demand", params={"category": "Health Beauty"})
    assert response.status_code == 200
    body = response.json()
    assert body["category"] == "Health Beauty"
    assert len(body["history"]) > 20
    assert body["metrics"]["selected"] in body["metrics"]


def test_delivery_queue_and_detail():
    if not artifact_ready():
        return
    listing = client.get("/api/deliveries", params={"limit": 5})
    assert listing.status_code == 200
    orders = listing.json()["orders"]
    assert len(orders) == 5
    assert "contributions" not in orders[0]
    detail = client.get(f"/api/deliveries/{orders[0]['order_id']}")
    assert detail.status_code == 200
    assert detail.json()["reasons"]


def test_unknown_order_is_404():
    if not artifact_ready():
        return
    response = client.get("/api/deliveries/not-a-real-order")
    assert response.status_code == 404


def test_scenario_changes_with_lead_time():
    if not artifact_ready():
        return
    short = client.post("/api/restock/scenario", json={"lead_weeks": 1, "service_level": 0.95, "demand_shock": 0})
    long = client.post("/api/restock/scenario", json={"lead_weeks": 4, "service_level": 0.95, "demand_shock": 0})
    assert short.status_code == 200 and long.status_code == 200
    assert short.json()["summary"]["fill_rate"] >= long.json()["summary"]["fill_rate"]


def test_copilot_answers_without_a_key(monkeypatch):
    if not artifact_ready():
        return
    monkeypatch.delenv("SCIO_LLM_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post("/api/copilot", json={"question": "What was the on-time delivery rate?"})
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "extractive"
    assert "on-time" in body["answer"].lower() or "On-time" in body["facts"]
