"""Download the public Olist Brazilian E-Commerce CSVs.

Source: https://github.com/olist/work-at-olist-data (no API key).
License: CC BY-NC-SA 4.0, published by Olist.
"""

from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets"

FILES = [
    "olist_customers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_orders_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "product_category_name_translation.csv",
]


def download(force: bool = False) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = RAW / name
        if target.exists() and target.stat().st_size > 0 and not force:
            print(f"present  {name}")
            continue
        url = f"{BASE}/{name}"
        print(f"download {name}")
        tmp = target.with_suffix(target.suffix + ".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(target)
    print(f"raw data ready in {RAW}")


if __name__ == "__main__":
    download(force="--force" in sys.argv)
