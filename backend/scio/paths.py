from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
ARTIFACT_DIR = ROOT / "data" / "artifacts"
MODEL_DIR = ARTIFACT_DIR / "models"
