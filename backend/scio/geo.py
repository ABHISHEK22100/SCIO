"""Great-circle distance between Brazilian zip-prefix centroids."""

from __future__ import annotations

import numpy as np
import pandas as pd

EARTH_KM = 6371.0


def zip_centroids(geolocation: pd.DataFrame) -> pd.DataFrame:
    """Median latitude and longitude for each zip-code prefix."""
    frame = geolocation.rename(
        columns={
            "geolocation_zip_code_prefix": "zip_prefix",
            "geolocation_lat": "lat",
            "geolocation_lng": "lng",
        }
    )
    frame = frame.dropna(subset=["zip_prefix", "lat", "lng"])
    # Drop coordinates outside a generous Brazil bounding box.
    frame = frame[frame["lat"].between(-35, 6) & frame["lng"].between(-75, -32)]
    return (
        frame.groupby("zip_prefix", as_index=False)[["lat", "lng"]]
        .median()
        .rename(columns={"zip_prefix": "zip"})
    )


def haversine_km(
    lat1: np.ndarray,
    lng1: np.ndarray,
    lat2: np.ndarray,
    lng2: np.ndarray,
) -> np.ndarray:
    lat1_r, lng1_r, lat2_r, lng2_r = map(np.radians, (lat1, lng1, lat2, lng2))
    dlat = lat2_r - lat1_r
    dlng = lng2_r - lng1_r
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlng / 2) ** 2
    return 2 * EARTH_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))
