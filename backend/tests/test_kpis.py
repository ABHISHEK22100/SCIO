import pandas as pd
import pytest

from scio.kpis import late_rate, on_time_rate


def _orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_status": ["delivered", "delivered", "shipped", "delivered"],
            "order_delivered_customer_date": [
                "2018-01-10",
                "2018-01-12",
                None,
                "2018-01-11",
            ],
            "order_estimated_delivery_date": [
                "2018-01-10",
                "2018-01-11",
                "2018-01-20",
                "2018-01-15",
            ],
        }
    )


def test_on_time_includes_same_calendar_day():
    assert on_time_rate(_orders()) == pytest.approx(2 / 3)


def test_late_rate_is_complement():
    orders = _orders()
    assert late_rate(orders) == pytest.approx(1 / 3)
    assert late_rate(orders) == pytest.approx(1 - on_time_rate(orders))


def test_on_time_requires_eligible_rows():
    empty = pd.DataFrame(
        {
            "order_status": ["shipped"],
            "order_delivered_customer_date": [None],
            "order_estimated_delivery_date": ["2018-01-01"],
        }
    )
    with pytest.raises(ValueError):
        on_time_rate(empty)
