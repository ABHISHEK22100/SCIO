import pandas as pd


def standardize_datetime_columns(
    df: pd.DataFrame,
    columns: list[str]
) -> pd.DataFrame:
    """
    Convert selected columns into datetime format.
    Preserve missing values and reject invalid non-null dates.
    """

    cleaned_df = df.copy()

    for column in columns:

        if column not in cleaned_df.columns:
            raise KeyError(f"Column not found: {column}")

        original = cleaned_df[column]
        converted = pd.to_datetime(original, errors="coerce")

        invalid_mask = original.notna() & converted.isna()

        if invalid_mask.any():
            raise ValueError(
                f"{invalid_mask.sum()} invalid date values found "
                f"in column: {column}"
            )

        cleaned_df[column] = converted

    return cleaned_df


def clean_text_columns(
    df: pd.DataFrame,
    columns: list[str]
) -> pd.DataFrame:
    """
    Remove leading and trailing whitespace from text columns.
    Preserve missing values.
    """

    cleaned_df = df.copy()

    for column in columns:

        if column not in cleaned_df.columns:
            raise KeyError(f"Column not found: {column}")

        cleaned_df[column] = cleaned_df[column].str.strip()

    return cleaned_df


def clean_geolocation(
    df: pd.DataFrame,
    city_column: str = "geolocation_city"
) -> pd.DataFrame:
    """
    Normalize verified Sao Paulo city variants
    and remove duplicate geolocation records.
    """

    cleaned_df = df.copy()

    if city_column not in cleaned_df.columns:
        raise KeyError(f"Column not found: {city_column}")

    # Normalize city text
    cleaned_df[city_column] = (
        cleaned_df[city_column]
        .str.strip()
        .str.lower()
    )

    # Verified Sao Paulo spelling variants
    city_mapping = {
        "sao paulo": "são paulo",
        "sãopaulo": "são paulo",
        "sa£o paulo": "são paulo"
    }

    cleaned_df[city_column] = (
        cleaned_df[city_column]
        .replace(city_mapping)
    )

    # Remove exact duplicate records after normalization
    cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)

    return cleaned_df