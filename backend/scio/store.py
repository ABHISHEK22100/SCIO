"""Load seeded dashboard artifacts."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from scio.paths import ARTIFACT_DIR


def _read(name: str):
    path = ARTIFACT_DIR / name
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run `python pipelines/download_data.py` and `python pipelines/build_artifacts.py`."
        )
    return json.loads(path.read_text())


@lru_cache(maxsize=1)
def overview() -> dict:
    return _read("overview.json")


@lru_cache(maxsize=1)
def demand() -> dict:
    return _read("demand.json")


@lru_cache(maxsize=1)
def delivery() -> dict:
    return _read("delivery.json")


@lru_cache(maxsize=1)
def anomalies() -> dict:
    return _read("anomalies.json")


@lru_cache(maxsize=1)
def restock() -> dict:
    return _read("restock.json")


@lru_cache(maxsize=1)
def methods() -> dict:
    return _read("methods.json")


@lru_cache(maxsize=1)
def metrics() -> dict:
    return _read("metrics.json")


@lru_cache(maxsize=1)
def corpus() -> list[dict]:
    return _read("copilot_corpus.json")


def artifact_ready() -> bool:
    required = [
        "overview.json",
        "demand.json",
        "delivery.json",
        "anomalies.json",
        "restock.json",
        "methods.json",
        "copilot_corpus.json",
    ]
    return all((ARTIFACT_DIR / name).exists() for name in required)


def clear_cache() -> None:
    for cached in (overview, demand, delivery, anomalies, restock, methods, metrics, corpus):
        cached.cache_clear()
