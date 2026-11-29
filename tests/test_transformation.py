import sys
from pathlib import Path

import pandas as pd
import pytest

# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from data_engineering.transformation import transform_olist_order_items


# =====================================================
# 1. SMALL TEST DATASET
# =====================================================

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "shipping_limit_date": ["2018-01-05", "2018-01-06"],
        "payment_count": [1, 2],
        "payment_types": [1, 2],
        "max_installments": [3, 6],
        "review_count": [1, None],

        "order_purchase_timestamp": pd.to_datetime([
            "2018-01-01", "2018-01-02"
        ]),

        "order_delivered_customer_date": pd.to_datetime([
            "2018-01-04", "2018-01-08"
        ]),

        "order_estimated_delivery_date": pd.to_datetime([
            "2018-01-05", "2018-01-07"
        ]),

        "seller_zip_code_prefix_x": [1000, 2000],
        "seller_city_x": ["city_a", "city_b"],
        "seller_state_x": ["SP", "RJ"]
    })


@pytest.fixture
def transformed_sample(sample_df):
    return transform_olist_order_items(sample_df)


# TEST 1: Row count preservation
def test_row_count_preservation(sample_df, transformed_sample):
    assert len(transformed_sample) == len(sample_df)


# TEST 2: Nullable integer conversion
def test_nullable_integer_conversion(transformed_sample):
    assert str(transformed_sample["review_count"].dtype) == "Int64"


# TEST 3: Seller column renaming
def test_seller_column_renaming(transformed_sample):
    assert "seller_city" in transformed_sample.columns
    assert "seller_city_x" not in transformed_sample.columns


# TEST 4: Delivery time calculation
def test_delivery_time_calculation(transformed_sample):
    assert transformed_sample.loc[0, "delivery_time_days"] == 3


# TEST 5: Delivery delay calculation
def test_delivery_delay_calculation(transformed_sample):
    assert transformed_sample.loc[0, "delivery_delay_days"] == -1
    assert transformed_sample.loc[1, "delivery_delay_days"] == 1


# TEST 6: Late delivery classification
def test_late_delivery_classification(transformed_sample):
    assert transformed_sample.loc[0, "is_late_delivery"] == 0
    assert transformed_sample.loc[1, "is_late_delivery"] == 1


# TEST 7: Original DataFrame preservation
def test_original_data_preservation(sample_df):
    original_df = sample_df.copy(deep=True)

    transform_olist_order_items(sample_df)

    pd.testing.assert_frame_equal(sample_df, original_df)


# =====================================================
# 2. REAL OLIST DATASET
# =====================================================

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "olist"
    / "order_item_base.parquet"
)

REFERENCE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "olist"
    / "order_item_transformed.parquet"
)


@pytest.fixture(scope="module")
def real_data():
    real_df = pd.read_parquet(INPUT_PATH)

    original_df = real_df.copy(deep=True)

    real_result = transform_olist_order_items(real_df)

    reference_df = pd.read_parquet(REFERENCE_PATH)

    return real_df, original_df, real_result, reference_df


# TEST 8: Real input dataset shape
def test_real_input_dataset_shape(real_data):
    real_df, _, _, _ = real_data

    assert real_df.shape == (112650, 38)


# TEST 9: Real output dataset shape
def test_real_output_dataset_shape(real_data):
    _, _, real_result, _ = real_data

    assert real_result.shape == (112650, 41)


# TEST 10: Business feature creation
def test_business_feature_creation(real_data):
    _, _, real_result, _ = real_data

    new_features = [
        "delivery_time_days",
        "delivery_delay_days",
        "is_late_delivery"
    ]

    assert all(
        col in real_result.columns
        for col in new_features
    )


# TEST 11: Missing delivery records
def test_missing_delivery_records(real_data):
    _, _, real_result, _ = real_data

    assert (
        real_result["delivery_time_days"].isna().sum() == 2454
    )

    assert (
        real_result["delivery_delay_days"].isna().sum() == 2454
    )


# TEST 12: Delivery classification
def test_real_delivery_classification(real_data):
    _, _, real_result, _ = real_data

    late_delivery = real_result["is_late_delivery"]

    assert late_delivery.isin([0, 1]).all() or late_delivery.isna().any()

    assert (
        late_delivery.isna().sum()
        == real_result["delivery_delay_days"].isna().sum()
    )


# TEST 13: Notebook output consistency
def test_notebook_output_consistency(real_data):
    _, _, real_result, reference_df = real_data

    pd.testing.assert_frame_equal(
        real_result,
        reference_df,
        check_dtype=False,
        check_exact=False,
        rtol=1e-9,
        atol=1e-9
    )


# TEST 14: Original real dataset preservation
def test_real_original_data_preservation(real_data):
    real_df, original_df, _, _ = real_data

    pd.testing.assert_frame_equal(real_df, original_df)

    assert "delivery_time_days" not in real_df.columns