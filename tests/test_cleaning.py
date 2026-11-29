import sys
from pathlib import Path

import pandas as pd
import pytest

# Project src folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from data_engineering.cleaning import (
    standardize_datetime_columns,
    clean_text_columns,
    clean_geolocation,
)


# TEST 1: Date standardization
def test_date_standardization():
    df = pd.DataFrame({
        "date": ["2024-01-01", "2024-02-01", None]
    })

    result = standardize_datetime_columns(df, ["date"])

    assert pd.api.types.is_datetime64_any_dtype(result["date"])
    assert result["date"].isna().sum() == 1


# TEST 2: Text cleaning
def test_text_cleaning():
    df = pd.DataFrame({
        "city": ["  lucknow  ", " delhi ", None]
    })

    result = clean_text_columns(df, ["city"])

    assert result.loc[0, "city"] == "lucknow"
    assert result.loc[1, "city"] == "delhi"
    assert pd.isna(result.loc[2, "city"])


# TEST 3: Geolocation cleaning
def test_geolocation_cleaning():
    df = pd.DataFrame({
        "geolocation_city": [
            "sao paulo",
            "são paulo",
            "sao paulo",
            "sa£o paulo",
            "delhi",
        ]
    })

    result = clean_geolocation(df)

    assert result["geolocation_city"].eq("são paulo").sum() == 1
    assert result["geolocation_city"].eq("delhi").sum() == 1
    assert len(result) == 2


# TEST 4: Invalid date handling
def test_invalid_date_handling():
    df = pd.DataFrame({
        "date": ["2024-01-01", "invalid-date"]
    })

    with pytest.raises(ValueError):
        standardize_datetime_columns(df, ["date"])


# TEST 5: Missing date column
def test_missing_date_column():
    df = pd.DataFrame({
        "city": ["Lucknow"]
    })

    with pytest.raises(KeyError):
        standardize_datetime_columns(df, ["date"])


# TEST 6: Missing text column
def test_missing_text_column():
    df = pd.DataFrame({
        "city": ["Lucknow"]
    })

    with pytest.raises(KeyError):
        clean_text_columns(df, ["address"])


# TEST 7: Missing geolocation column
def test_missing_geolocation_column():
    df = pd.DataFrame({
        "city": ["Lucknow"]
    })

    with pytest.raises(KeyError):
        clean_geolocation(df)