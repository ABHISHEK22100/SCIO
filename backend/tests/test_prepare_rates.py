import pandas as pd

from scio.prepare import add_point_in_time_rates


def test_seller_rate_ignores_deliveries_after_purchase():
    facts = pd.DataFrame(
        {
            "order_id": ["a", "b", "c"],
            "order_purchase_timestamp": pd.to_datetime(
                ["2018-01-01", "2018-01-10", "2018-01-20"]
            ),
            "order_delivered_customer_date": pd.to_datetime(
                ["2018-01-05", "2018-01-15", "2018-01-25"]
            ),
            "seller_id": ["s1", "s1", "s1"],
            "category": ["toys", "toys", "toys"],
            "customer_state": ["SP", "SP", "SP"],
            "is_labeled": [True, True, True],
            "is_late": [1, 0, 1],
        }
    )
    rated = add_point_in_time_rates(facts, prior_strength=0.0)
    by_id = rated.set_index("order_id")
    # First order has no completed prior delivery.
    assert by_id.loc["a", "seller_prior_orders"] == 0
    # Second order can see the first delivery, which was late.
    assert by_id.loc["b", "seller_prior_orders"] == 1
    assert by_id.loc["b", "seller_late_rate"] == 1
    # Third order sees both earlier deliveries.
    assert by_id.loc["c", "seller_prior_orders"] == 2
    assert by_id.loc["c", "seller_late_rate"] == 0.5
