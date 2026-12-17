import pandas as pd
import pytest

from features.store_item_features import (
    create_calendar_features,
    build_store_item_features
)


@pytest.fixture
def sample_data():
    dates = pd.date_range("2024-01-01", periods=40)

    return pd.DataFrame({
        "date": dates,
        "store": [1] * 40,
        "item": [1] * 40,
        "sales": range(10, 50)
    })


def test_calendar_features(sample_data):
    result = create_calendar_features(sample_data)

    expected_columns = [
        "year",
        "month",
        "day",
        "day_of_week",
        "day_of_year",
        "week_of_year",
        "is_weekend"
    ]

    for column in expected_columns:
        assert column in result.columns


def test_lag_features(sample_data):
    result = build_store_item_features(sample_data)

    assert pd.isna(result.loc[0, "lag_1"])
    assert result.loc[1, "lag_1"] == 10
    assert result.loc[7, "lag_7"] == 10


def test_rolling_features(sample_data):
    result = build_store_item_features(sample_data)

    assert pd.isna(result.loc[6, "rolling_mean_7"])
    assert result.loc[7, "rolling_mean_7"] == 13


def test_input_dataframe_unchanged(sample_data):
    original = sample_data.copy(deep=True)

    build_store_item_features(sample_data)

    pd.testing.assert_frame_equal(sample_data, original)


def test_missing_required_column(sample_data):
    invalid_data = sample_data.drop(columns=["sales"])

    with pytest.raises(KeyError):
        build_store_item_features(invalid_data)