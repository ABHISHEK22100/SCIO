# SCIO

**Olist marketplace operations desk: restock reviews, late-delivery risk, and weekly watchlist alerts from one public history.**

SCIO (Supply Chain Intelligence & Optimization) is a local decision-support app for a Brazilian marketplace. It opens on the public Olist extract and answers three questions: what to restock, which orders were likely to arrive late, and where a week broke from its recent pattern.

Built by **Abhishek Kumar**. Code is MIT licensed, copyright 2026 Abhishek Kumar.

The pre-rebuild SCIO project lives on the [`legacy`](https://github.com/ABHISHEK22100/SCIO/tree/legacy) branch.

## Screenshots

![Overview](docs/screenshots/overview.png)

![Demand forecast](docs/screenshots/demand.png)

![Delivery review](docs/screenshots/delivery_detail.png)

![Watchlist](docs/screenshots/watchlist.png)

![Restock](docs/screenshots/restock.png)

![Copilot](docs/screenshots/copilot_answer.png)

![Methods](docs/screenshots/methods.png)

![Overview on a phone](docs/screenshots/overview_mobile.png)

![Overview in dark mode](docs/screenshots/overview_dark.png)

## Key results

The public extract ends in 2018. The desk is dated to the last complete week, 26 August 2018. Figures below are taken from `data/artifacts/metrics.json`.

| Result | Window | Figure |
|---|---|---|
| On-time delivery, all labeled orders | 2016–2018 | **93.2%** |
| On-time delivery | Jun–Aug 2018 | 96.4% |
| Demand forecast, Holt trend | 8 weeks from 2 Jul 2018 | **25.7% WAPE** |
| Demand baseline, seasonal naive | same holdout | 48.0% WAPE |
| Demand challenger, XGBoost | same holdout | 28.4% WAPE |
| Delay model, May validation | May 2018 | **ROC-AUC 0.73** |
| Delay model, later holdout | Jun–Aug 2018 | **ROC-AUC 0.59** |
| Restock policy fill rate | same 8 weeks | **97.5%** |
| Naive last-week order fill rate | same 8 weeks | 100%, with higher average stock |

The delay model was selected on May 2018 only. June ranking held up (ROC-AUC 0.77). August did not: the median promise shortened to 13 days, and a simple promise-window rule ranked that month better than the selected model. The Methods page reports that drift.

Olist does not publish warehouse stock. Restock figures are a planning simulation on observed demand, with the lead time and service level stated in the app.

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS |
| Backend | FastAPI, Python |
| Models | Holt trend, XGBoost, Isolation Forest, SHAP |
| Data | pandas, NumPy, statsmodels, SciPy |
| Tests | pytest, Vitest, ESLint, TypeScript |

## Quick start

Python 3.11+ and Node 20+ are enough. No paid API key is required. Seeded artifacts in `data/artifacts/` let the desk start immediately.

```bash
pip install -r requirements.txt
cd frontend && npm install && cd ..
make dev
```

Open [http://localhost:3000](http://localhost:3000). The API listens on port 8000.

A virtual environment is recommended:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd frontend && npm install && cd ..
make dev
```

## Data

The desk reads precomputed artifacts. Raw Olist CSVs are **not** committed.

To rebuild the artifacts from the public files:

```bash
python pipelines/download_data.py
PYTHONPATH=backend python pipelines/build_artifacts.py
```

`pipelines/download_data.py` fetches the Brazilian E-Commerce Public Dataset by Olist from the public [olist/work-at-olist-data](https://github.com/olist/work-at-olist-data) mirror. No API key is required. The dataset is licensed CC BY-NC-SA 4.0; that license still applies to the Olist files and to derived tables.

Optional language-model rewrite of the copilot notes:

```bash
export SCIO_LLM_API_KEY=...
# optional: SCIO_LLM_BASE_URL, SCIO_LLM_MODEL
```

Without a key, the copilot stays extractive and answers from the measured snapshot.

## Tests

```bash
PYTHONPATH=backend python -m pytest -q
cd frontend && npm test && npm run typecheck && npm run lint && npm run build
```

## Project structure

```text
backend/scio/          API, features, models, copilot
backend/tests/         KPI, leakage, inventory, and API tests
frontend/              Next.js operations desk
pipelines/             Download and artifact build
data/artifacts/        Seeded metrics the desk reads on startup
data/raw/              Downloaded Olist CSVs, not committed
docs/METHODS.md        Model card notes
docs/screenshots/      Desk screenshots
```

## Architecture

```mermaid
flowchart LR
  raw[Olist CSVs] --> prep[Order facts and point-in-time rates]
  prep --> demand[Weekly category demand]
  prep --> delay[Delivery delay model]
  prep --> watch[Watchlist]
  demand --> restock[Restock backtest]
  demand --> artifacts[Seeded artifacts]
  delay --> artifacts
  watch --> artifacts
  restock --> artifacts
  artifacts --> api[FastAPI]
  api --> ui[Next.js desk]
  api --> copilot[Extractive copilot]
```

## Previous version

The original SCIO notebooks, data-engineering pipeline, and reports remain available on the [`legacy`](https://github.com/ABHISHEK22100/SCIO/tree/legacy) branch. This branch is the rebuilt operations desk.

## License

MIT © 2026 Abhishek Kumar. See [LICENSE](LICENSE).
