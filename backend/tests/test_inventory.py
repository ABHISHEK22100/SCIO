import numpy as np

from scio.inventory import naive_series, policy_for_series, simulate_series


def test_safety_stock_rises_with_service_level():
    demand = np.array([10, 12, 9, 11, 13, 10, 12, 8, 14, 11], dtype=float)
    low = policy_for_series(demand, lead_weeks=2, service_level=0.90)
    high = policy_for_series(demand, lead_weeks=2, service_level=0.99)
    assert high["safety_stock"] > low["safety_stock"]
    assert high["reorder_point"] > low["reorder_point"]


def test_simulation_never_fulfills_more_than_demand():
    demand = np.array([5, 20, 4, 18, 6, 7, 30, 5], dtype=float)
    result = simulate_series(demand, lead_weeks=2, service_level=0.95, policy_history=demand)
    assert 0 <= result["fill_rate"] <= 1
    assert result["fulfilled_units"] + result["unmet_units"] == result["demand_units"]
    naive = naive_series(demand, lead_weeks=2)
    assert 0 <= naive["fill_rate"] <= 1
    assert naive["avg_on_hand"] >= 0
