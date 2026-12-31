.PHONY: setup data train dev test lint typecheck

PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

setup:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install -r requirements.txt
	cd frontend && npm install

data:
	$(PYTHON) pipelines/download_data.py

train: data
	PYTHONPATH=backend $(PYTHON) pipelines/build_artifacts.py

dev:
	@echo "Starting SCIO API on :8000 and the desk on :3000"
	PYTHONPATH=backend $(PYTHON) -m uvicorn scio.api:app --host 127.0.0.1 --port 8000 & \
	cd frontend && npm run dev

test:
	PYTHONPATH=backend $(PYTHON) -m pytest -q
	cd frontend && npm test

lint:
	cd frontend && npm run lint

typecheck:
	cd frontend && npm run typecheck
