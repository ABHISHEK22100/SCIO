# 🚀 SCIO — Supply Chain Intelligence & Optimization Platform

**An AI-powered platform for Supply Chain Analytics, Machine Learning, Optimization and Generative AI.**

> Don't just build a model. Engineer an intelligent system that solves a real business problem.

---

## 📌 Project Overview

SCIO (Supply Chain Intelligence & Optimization) is an end-to-end data science and machine learning project designed to analyze supply chain operations and develop intelligent, data-driven decision-support capabilities.

The platform aims to combine Data Engineering, Business Analytics, Machine Learning, Optimization and Generative AI to address practical supply chain challenges.

### Business Problems

SCIO is designed to investigate and address:

- Demand forecasting and demand variability.
- Delivery delays and logistics performance.
- Inventory intelligence and stockout risks.
- Supply chain anomalies.
- Inventory replenishment and optimization.
- Supply chain knowledge retrieval through a RAG-based AI assistant.

---

## 🎯 Project Objectives

1. Build a reliable data engineering and database foundation.
2. Perform comprehensive EDA and statistical analysis.
3. Identify operational patterns and business KPIs.
4. Develop predictive machine learning models.
5. Explore inventory and supply chain optimization.
6. Build a RAG-based Supply Chain AI Copilot.
7. Integrate models through APIs and an interactive dashboard.
8. Implement testing, experiment tracking, monitoring and deployment.

---

## 🏗️ Project Architecture

SCIO follows a modular, phase-wise development approach:

```text
Data Sources
     |
     v
Data Engineering & Data Validation
     |
     v
Database & SQL Layer
     |
     v
EDA & Business Analytics
     |
     v
Feature Engineering & Preprocessing
     |
     v
Machine Learning Models
     |
     v
Optimization & Decision Support
     |
     v
Generative AI / RAG Copilot
     |
     v
FastAPI Backend
     |
     v
Streamlit Dashboard
     |
     v
Testing, Monitoring & Deployment
```

*Note: This represents the target platform architecture, not a claim that every component is already implemented.*

---

## 📊 Datasets

SCIO uses separate datasets for different analytical problems. They are not assumed to represent one unified transactional system.

| Dataset | Purpose | Important limitation |
|---|---|---|
| Brazilian E-Commerce (Olist) | Orders, sales and delivery analytics | No historical warehouse inventory snapshots |
| Store Item Demand Forecasting | Store-item demand and time-series analysis | Test targets must remain isolated |
| Synthetic Supply Chain Inventory | Inventory and replenishment analysis | Synthetic data; stockout target is constant |
| Automotive Supply Chain | Network, BOM, capacity and flow analysis | Workbook-specific structure and semantics require validation |

### Dataset Governance

- Preserve raw source data.
- Keep unrelated datasets separate.
- Validate observation granularity before analysis.
- Prevent target leakage.
- Clearly identify synthetic data.
- Document dataset limitations before model development.

---

## 🧰 Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| Statistics | SciPy, Statsmodels |
| Database | PostgreSQL, SQL |
| Machine Learning | Scikit-learn, XGBoost |
| Explainability | SHAP |
| Deep Learning | TensorFlow / Keras (when justified) |
| Optimization | SciPy |
| Generative AI | LLMs, RAG, LangChain, LangGraph, FAISS |
| Backend | FastAPI |
| Dashboard | Streamlit |
| Experiment Tracking | MLflow |
| Testing | Pytest |
| Monitoring | Evidently |
| Version Control | Git, GitHub |
| Deployment | Docker |

Technologies will be introduced when justified by the business requirement, rather than adding unnecessary complexity.

---

## 📁 Repository Structure

```text
SCIO/
│
├── configs/
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
│
├── docs/
│   ├── 01_PROJECT_FOUNDATION.md
│   ├── 02_DATA_COLLECTION.md
│   ├── 03_DATA_DICTIONARY.md
│   ├── 04_DATA_QUALITY_ASSESSMENT.md
│   ├── 05_DATA_CLEANING_STRATEGY.md
│   ├── 05_DATA_TRANSFORMATION.md
│   ├── 06_FEATURE_ENGINEERING.md
│   ├── 07_DATA_INTEGRATION.md
│   ├── 08_DATABASE_DESIGN.md
│   ├── 09_POSTGRESQL_INTEGRATION.md
│   ├── 10_DATA_PIPELINE_DEVELOPMENT.md
│   ├── 11_DATA_VALIDATION.md
│   └── 12_KPI_DICTIONARY.md
│
├── notebooks/
│   ├── 01_olist_dataset_inspection.ipynb
│   ├── 03_inventory_dataset_inspection.ipynb
│   ├── 05_data_reconciliation.ipynb
│   ├── 08_automotive_network_analytics.ipynb
│   ├── 09_business_insights_report.ipynb
│   └── 10_demand_analytics.ipynb
│
├── reports/
│   └── eda/
│
├── models/
├── sql/
├── src/
│   └── analytics/
│       ├── __init__.py
│       └── kpi_calculations.py
│
├── tests/
│   └── unit/
│       └── test_kpi_calculations.py
│
├── .gitignore
└── README.md
```

*This is a documented snapshot of the relevant project structure. Additional files and modules may exist in the repository.*

---

## 📈 Development Progress

| Phase | Description | Status |
|---|---|---|
| 1 | Project Foundation | Completed |
| 2 | Data Engineering & Database Integration | Reported completed |
| 3 | EDA & Business Analytics | Major analytical work completed; final audit pending |
| 4 | Machine Learning Development | Pending |
| 5 | Model Evaluation & Optimization | Pending |
| 6 | Generative AI & RAG Copilot | Pending |
| 7 | API & Dashboard Development | Pending |
| 8 | Testing, Docker & Deployment | Pending |
| 9 | Monitoring & Documentation | In Progress |

### Phase 3 — Work Completed

- Olist delivery and business analytics.
- Store-item demand and time-series analysis.
- Synthetic inventory analysis and data limitations.
- Automotive network and BOM analysis.
- Business insights documentation.
- KPI dictionary.
- Reusable delivery KPI calculation functions.
- Unit tests for KPI calculations.
- Dataset-specific analytical notebooks.

**Validation:** The latest recorded full test run passed 31 tests.

---

## ⚙️ Development Environment

The project was developed using:

- Windows
- Python 3.11.18
- Anaconda
- Conda environment: `scio`
- VS Code
- JupyterLab
- PostgreSQL
- Git and GitHub

### Environment Setup

Create and activate a Conda environment:

```bash
conda create -n scio python=3.11
conda activate scio
```

Install the project's required dependencies according to its dependency manifest.

Open the repository in VS Code and select the `scio` Python interpreter.

### Run Tests

From the project root:

```bash
python -m pytest -v tests/
```

The recorded validation run used the project's Python 3.11.18 environment.

---

## 🧪 Engineering Principles

- Modular and reusable code.
- Reproducible analysis.
- Data leakage prevention.
- Business-driven feature selection.
- Evidence-based conclusions.
- No fabricated metrics or model results.
- Clear distinction between real and synthetic datasets.
- Unit testing and data validation.
- CPU-conscious implementation.

---

## 🚧 Future Development

The following capabilities are planned for subsequent phases:

- Demand Forecasting.
- Delivery Delay Prediction.
- Anomaly Detection.
- Inventory Intelligence and Stockout Prediction.
- Inventory Optimization.
- RAG-based Supply Chain AI Copilot.
- FastAPI services.
- Streamlit dashboard.
- MLflow experiment tracking.
- Docker-based deployment.
- Model monitoring.

---

## 👨‍💻 Project Repository

**GitHub:** https://github.com/ABHISHEK22100/SCIO

**Branch:** `main`

---

## 📜 Project Motto

> Don't just build a model. Engineer an intelligent system that solves a real business problem.
