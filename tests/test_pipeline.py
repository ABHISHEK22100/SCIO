import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from data_engineering.pipeline import load_config


def test_load_config_returns_dictionary():
    config = load_config()

    assert isinstance(config, dict)


def test_config_contains_required_sections():
    config = load_config()

    assert "pipeline" in config
    assert "paths" in config
    assert "execution" in config
    assert "logging" in config


def test_input_file_exists():
    config = load_config()

    input_path = PROJECT_ROOT / config["paths"]["input"]

    assert input_path.exists()


def test_output_configuration():
    config = load_config()

    output_path = config["paths"]["output"]

    assert output_path.endswith(".parquet")


def test_pipeline_execution_settings():
    config = load_config()

    assert config["execution"]["validate_row_count"] is True
    assert config["execution"]["overwrite"] is False