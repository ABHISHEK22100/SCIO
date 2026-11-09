# SCIO — Supply Chain Intelligence & Optimization Platform

**Project Type:** End-to-End Data Science, Machine Learning, Generative AI & Optimization Platform

**Project Status:** Foundation Phase

---

## 1. Project Overview

SCIO (Supply Chain Intelligence & Optimization) is an AI-powered platform designed to improve supply chain operations through data analytics, predictive machine learning, inventory intelligence, optimization algorithms and Generative AI.

The platform aims to transform raw supply chain data into actionable business insights and intelligent operational decisions.

## 2. Problem Definition

Supply chain operations involve several interconnected challenges:

- Demand uncertainty and inaccurate forecasting.
- Delivery delays and operational inefficiencies.
- Inventory imbalance and stockout risks.
- Supplier performance variations.
- Inefficient resource and transportation allocation.
- Lack of centralized operational intelligence.

SCIO aims to address these challenges through an integrated data-driven intelligence platform.

## 3. Project Objectives

1. Build reliable data engineering pipelines.
2. Perform supply chain analytics and business intelligence.
3. Develop demand forecasting models.
4. Predict delivery delays.
5. Detect operational anomalies.
6. Develop inventory intelligence and stockout prediction capabilities where suitable data is available.
7. Implement inventory and network optimization.
8. Build a RAG-based Supply Chain AI Copilot.
9. Develop an interactive application and dashboard.
10. Implement testing, monitoring and deployment.

## 4. Project Scope

### Included

- Data Engineering and SQL.
- Exploratory Data Analysis.
- Machine Learning and Predictive Analytics.
- Demand Forecasting.
- Delivery Delay Prediction.
- Anomaly Detection.
- Inventory Intelligence.
- Inventory Optimization.
- Supply Chain Network Optimization.
- Generative AI and RAG.
- FastAPI Backend.
- Streamlit Dashboard.
- Model Monitoring and Deployment.

### Excluded from Initial Scope

- Direct integration with live enterprise ERP systems.
- Real-time industrial hardware integration.
- Production deployment in an actual supply chain organization.

These may be considered future extensions.

## 5. Project Motto

**Don't just build a model. Engineer an intelligent system that solves a real business problem.**

---

## 6. Functional Requirements

Functional requirements define the operations and capabilities SCIO must provide.

### FR-01: Data Engineering
- Ingest data from multiple datasets.
- Perform data validation and cleaning.
- Transform raw data into structured datasets.
- Support SQL-based data storage and querying.

### FR-02: Business Analytics
- Generate supply chain performance reports.
- Analyze sales, orders, delivery and inventory patterns.
- Identify operational trends and business insights.

### FR-03: Demand Forecasting
- Forecast future product demand.
- Evaluate forecasting performance.
- Support demand planning decisions.

### FR-04: Delivery Delay Prediction
- Predict potential delivery delays.
- Identify important delay-related factors.
- Provide interpretable model outputs.

### FR-05: Anomaly Detection
- Identify unusual patterns in operational data.
- Highlight potentially abnormal transactions and activities.

### FR-06: Inventory Intelligence
- Analyze inventory levels and demand.
- Identify potential inventory risks.
- Support stockout-risk analysis where suitable target data is available.

### FR-07: Inventory and Network Optimization
- Analyze reorder and inventory decisions.
- Explore resource allocation and transportation constraints.
- Optimize supply chain network flows using suitable optimization methods.

### FR-08: Generative AI Copilot
- Answer supply chain-related questions.
- Retrieve relevant information from connected knowledge sources.
- Generate evidence-grounded operational explanations.

### FR-09: Application and Dashboard
- Provide an interactive Streamlit dashboard.
- Expose model predictions through APIs.
- Present analytical insights and optimization results.

---

## 7. Non-Functional Requirements

Non-functional requirements define the quality, reliability and operational expectations of the platform.

- **Performance:** Prefer efficient and CPU-friendly implementations.
- **Scalability:** Maintain modular architecture to support future expansion.
- **Maintainability:** Use reusable components and organized project modules.
- **Reliability:** Implement data validation, error handling and testing.
- **Reproducibility:** Maintain consistent configurations and experiment records.
- **Security:** Protect credentials, sensitive information and API access.
- **Interpretability:** Provide explanations for important ML predictions.
- **Monitoring:** Track model and data quality after deployment.
- **Documentation:** Maintain technical and project documentation.

---

## 8. Stakeholder Identification

| Stakeholder | Responsibility / Interest |
|---|---|
| Supply Chain Manager | Operational planning and decision-making |
| Demand Planner | Demand forecasting and planning |
| Inventory Manager | Inventory availability and stock management |
| Procurement Manager | Supplier and procurement performance |
| Logistics Manager | Delivery and transportation performance |
| Data Scientist | Analytics and predictive model development |
| Data Engineer | Data pipelines and data infrastructure |
| ML Engineer | Model integration and deployment |
| Business Analyst | Business reporting and performance analysis |
| Platform Administrator | Application reliability and access management |

---

## 9. Business KPIs

The following KPIs will help evaluate supply chain performance.

| KPI | Business Purpose |
|---|---|
| Forecast Accuracy | Evaluate demand forecasting quality |
| Mean Absolute Error (MAE) | Measure forecasting error |
| Root Mean Squared Error (RMSE) | Measure the magnitude of prediction errors |
| Delivery Delay Rate | Measure delayed deliveries |
| On-Time Delivery Rate | Measure delivery reliability |
| Stockout Rate | Measure inventory availability failures |
| Inventory Turnover | Evaluate inventory utilization |
| Inventory Holding Cost | Measure inventory carrying expenses |
| Supplier Lead Time | Evaluate supplier delivery duration |
| Transportation Utilization | Evaluate transportation capacity usage |

**Note:** KPI values and improvement targets will be established only after baseline analysis. No performance results are assumed at this stage.

---

## 10. Dataset Research & Inspection

Four datasets were researched and inspected for their suitability in different SCIO modules.

### 10.1 Olist Brazilian E-Commerce Dataset

**Assigned Role:** Primary Transactional Dataset

**Dataset Overview:**
- Orders: 99,441 records
- Order Items: 112,650 records
- Customers: 99,441 records
- Payments: 103,886 records
- Reviews: 99,224 records
- Products: 32,951 records
- Sellers: 3,095 records
- Geolocation: 1,000,163 records
- Category Translation: 71 records

**Potential Applications:**
- Business analytics.
- Delivery delay prediction.
- Customer and seller analysis.
- Order and payment analytics.

**Inspection Findings:**
- Dataset relationships and selected foreign-key references were validated.
- Missing values were identified in several columns.
- Geolocation contained 261,831 exact duplicate rows.
- Date coverage: September 2016 to October 2018.

**Limitations:**
- No historical inventory snapshots.
- Limited historical time coverage.
- Dataset license: CC BY-NC-SA 4.0.

### 10.2 Store Item Demand Forecasting Dataset

**Assigned Role:** Demand Forecasting Benchmark

**Dataset Overview:**
- Training records: 913,000
- Test records: 45,000
- Unique stores: 10
- Unique items: 50
- Store-item combinations: 500
- Training period: 2013-01-01 to 2017-12-31
- Test period: 2018-01-01 to 2018-03-31

**Inspection Findings:**
- No missing values detected.
- No exact duplicate rows detected.
- No duplicate date-store-item business keys detected.
- All 500 store-item combinations were represented.
- Training data contained 1,826 observations per combination.
- Potential high-sales outliers were identified and preserved.

**Potential Applications:**
- Time-series demand forecasting.
- Sales pattern analysis.
- Forecast evaluation and comparison.

**Limitations:**
- Competition benchmark rather than verified enterprise sales data.
- Limited business context about stores and products.

### 10.3 High-Dimensional Supply Chain Inventory Dataset

**Assigned Role:** Inventory Intelligence Prototype

**Dataset Overview:**
- Records: 91,250
- Columns: 15
- Unique SKUs: 50
- Warehouses: 5
- Suppliers: 10
- Regions: 4
- Date coverage: 2024-01-01 to 2024-12-30

**Inspection Findings:**
- No missing values detected.
- No exact duplicate rows detected.
- No duplicate date-SKU-warehouse business keys detected.
- Stockout_Flag contained only zero values.
- Order_Quantity was zero in approximately 94.49% of records.
- A replenishment-related temporal pattern was observed and requires further validation.

**Potential Applications:**
- Inventory analytics.
- Reorder-point analysis.
- Inventory level monitoring.
- Demand and inventory relationship analysis.

**Limitations:**
- Synthetic dataset.
- Stockout classification is not supported by the constant target.
- Source reported 91,251 records, while the inspected file contained 91,250 records.
- The final date, 2024-12-31, was absent.

### 10.4 Automotive Supply Chain Dataset

**Assigned Role:** Supply Chain Network Optimization Research Benchmark

**Source and Licensing:**

- Repository: Mendeley Data
- Dataset DOI: 10.17632/pr3sdy5vp3.1
- Contributors: Andre Moetz, Mathias Quetschlich, Boris Otto
- Publication Date: 9 May 2020
- License: Creative Commons Attribution 4.0 International (CC BY 4.0)
- Usage: Research, educational and analytical purposes, subject to license terms.
- Attribution: Original dataset contributors and source must be acknowledged.
- Source: https://data.mendeley.com/datasets/pr3sdy5vp3/1

**Dataset Overview:**
- File format: XLSB
- Worksheets: 12
- Products: 28,049
- Nodes: 12
- Arcs: 11
- BOM records: 87,059
- Demand records: 28,000
- Initial inventory records: 82
- Initial flow records: 117

**Inspection Findings:**
- No missing values detected across the 12 worksheets.
- No exact duplicate rows detected.
- Selected business-key validations returned zero duplicates.
- BOM parent and child product references were valid.
- Selected network node references were valid.
- Demand planning horizon: periods 61–74.

**Potential Applications:**
- Multi-echelon supply chain optimization.
- Production planning.
- Bill of Materials analysis.
- Material requirement planning.
- Transportation and network flow optimization.

**Limitations:**
- Transportation size was consistently zero.
- Safety stock was consistently zero.
- Demand quantity was consistently one.
- Planned-flow records covered periods 61–70, while demand covered periods 61–74.
- Product identifiers had inconsistent data types across worksheets.

### 10.5 Overall Research Conclusion

The four datasets provide complementary information for different SCIO modules.

They differ in data nature, structure, business context and limitations.

Each dataset will maintain an independent ingestion and validation pipeline. Dataset integration will only be performed when a valid business relationship exists.

Real transactional data, synthetic data and research benchmarks will remain clearly distinguished throughout the project.

---

## 11. Dataset Comparison & Evaluation

The four selected datasets were evaluated based on their business relevance, data characteristics, quality and suitability for SCIO modules.

### 11.1 Comparative Evaluation

| Evaluation Criteria | Olist | Store Item Demand | Inventory | Automotive |
|---|---|---|---|---|
| Business Analytics | High | Limited | Medium | Limited |
| Demand Forecasting | Limited | High | Medium | Limited |
| Delivery Delay Prediction | High | Not Suitable | Limited | Not Suitable |
| Inventory Intelligence | Limited | Not Suitable | High | Medium |
| Network Optimization | Not Suitable | Not Suitable | Limited | High |
| Data Nature | Real Transactions | Competition Benchmark | Synthetic | Research Benchmark |
| Data Structure | Multiple CSVs | CSV Files | Single CSV | Multi-sheet XLSB |

*Note: These are qualitative suitability assessments based on the inspected dataset structures and available information, not measured model performance.*

### 11.2 Dataset-Specific Evaluation

**Olist**
- Strong business relevance for e-commerce analytics.
- Contains order, payment, customer, seller and delivery information.
- Suitable for delivery-related predictive analytics.
- Does not provide historical inventory snapshots.

**Store Item Demand**
- Contains five years of daily historical sales.
- Includes 10 stores and 50 items.
- Suitable for time-series forecasting experiments.
- Limited real-world business context.

**Inventory Dataset**
- Contains inventory levels, units sold, reorder points and supplier lead times.
- Useful for inventory intelligence prototyping.
- Synthetic data must be clearly distinguished from real operational data.
- Constant stockout target prevents meaningful stockout classification.

**Automotive Dataset**
- Contains products, BOM relationships, network nodes, arcs, demand and inventory information.
- Suitable for research and experimentation in supply chain network optimization.
- Certain constant parameters and planning-horizon differences require consideration.

### 11.3 Dataset Selection Priorities

| Priority | Dataset | Reason |
|---|---|---|
| P0 | Olist | Primary transactional and business analytics dataset |
| P1 | Store Item Demand | Dedicated demand forecasting benchmark |
| P1 | Inventory | Inventory intelligence prototype |
| P2 | Automotive | Network optimization research benchmark |

### 11.4 Comparison Conclusion

No single dataset provides all the information required by SCIO.

Therefore, a modular multi-dataset architecture is preferred.

Each dataset will support specific business capabilities through independent data pipelines. Integration will only occur when compatible structures and valid business relationships are established.

The final technical suitability of each dataset will be evaluated again during module implementation.

---

## 12. Final Dataset Selection

Based on dataset research, inspection and comparative evaluation, four datasets have been selected for the SCIO platform.

### 12.1 Selected Datasets

| Dataset | Assigned Modules | Priority | Data Nature |
|---|---|---|---|
| Olist | Business Analytics, Delivery Delay Prediction | P0 | Real Transactions |
| Store Item Demand | Demand Forecasting | P1 | Competition Benchmark |
| Inventory Dataset | Inventory Intelligence | P1 | Synthetic |
| Automotive Supply Chain | Network Optimization | P2 | Research Benchmark |

### 12.2 Selection Rationale

**Olist — Primary Dataset**
- Selected for transaction-level business analytics.
- Provides order, customer, seller, payment and delivery information.
- Supports delivery-related predictive analytics.

**Store Item Demand**
- Selected for daily time-series forecasting experiments.
- Provides historical sales across multiple stores and products.

**Inventory Dataset**
- Selected for inventory intelligence prototyping.
- Provides inventory levels, sales, reorder points and supplier lead times.
- Stockout classification is excluded because the target contains only zero values.

**Automotive Supply Chain**
- Selected for network optimization research.
- Provides network structure, BOM relationships, demand, initial inventory and flow information.

### 12.3 Dataset Architecture Decision

1. Each dataset will have an independent ingestion pipeline.
2. Raw datasets will remain separately organized.
3. Dataset-specific transformations and validations will be maintained.
4. Cross-dataset integration will only happen when valid business relationships exist.
5. Real, synthetic and benchmark data will remain clearly distinguished.

### 12.4 Final Decision

All four datasets are strategically selected for their respective SCIO modules.

Their limitations, technical suitability and licensing conditions will be considered during implementation.

Dataset selection does not imply that every planned model can be developed from the available data.

---

## 13. Data Availability Assessment

Data availability was evaluated to determine whether the selected datasets provide the information required by the planned SCIO modules.

### 13.1 Module-wise Data Availability

| SCIO Module | Required Data | Available Dataset | Availability |
|---|---|---|---|
| Business Analytics | Orders, sales, payments, customers | Olist | Available |
| Demand Forecasting | Historical sales and dates | Store Item Demand | Available |
| Delivery Delay Prediction | Order and delivery timestamps | Olist | Available |
| Anomaly Detection | Historical operational data | Multiple datasets | Partially Available |
| Inventory Intelligence | Inventory levels, sales, reorder points | Inventory Dataset | Available |
| Stockout Prediction | Historical stockout events and target labels | Inventory Dataset | Not Suitable |
| Inventory Optimization | Inventory, demand, lead times and constraints | Inventory and Automotive | Partially Available |
| Network Optimization | Nodes, arcs, capacities, demand and flows | Automotive | Available for research |
| Seller Performance Analytics | Seller, order and delivery information | Olist | Partially Available |
| Synthetic Supplier Performance Analysis | Supplier, inventory and lead-time information | Inventory Dataset | Partially Available |
| RAG-based AI Copilot | Supply chain documents and knowledge sources | Not yet collected | Pending |

### 13.2 Identified Data Gaps

1. Olist does not contain historical inventory snapshots.
2. The Inventory dataset has a constant Stockout_Flag target.
3. The Inventory dataset is synthetic and requires careful interpretation.
4. Automotive planned-flow information covers fewer periods than demand information.
5. Seller performance metrics may require additional feature engineering using Olist data.
6. Synthetic supplier performance metrics require careful interpretation and validation.
7. Knowledge documents for the RAG-based Copilot have not yet been collected.

### 13.3 Data Availability Decisions

- Use Olist for transaction analytics and delivery-related prediction.
- Use Store Item Demand for forecasting experiments.
- Use the synthetic Inventory dataset for inventory intelligence prototyping.
- Use Automotive data for research-based network optimization.
- Do not develop stockout classification using the constant target.
- Identify additional data requirements before implementing modules that lack sufficient information.

### 13.4 Final Assessment

The selected datasets provide a foundation for several major SCIO modules.

However, data availability is not uniform across all modules.

Additional data collection, feature engineering and validation may be required during implementation.

The availability of a dataset does not guarantee that it is sufficient for every predictive or optimization task.

---

## 14. System Architecture

### 14.1 Architecture Overview

SCIO will follow a modular, layered architecture that separates data ingestion, processing, analytics, machine learning, optimization and application delivery.

The architecture will support multiple independent datasets while allowing controlled integration wherever valid business relationships exist.

### 14.2 Architecture Layers

**Layer 1 — Data Sources**

Data will originate from multiple sources:

- Olist E-Commerce Dataset.
- Store Item Demand Dataset.
- Synthetic Inventory Dataset.
- Automotive Supply Chain Dataset.
- Additional supply chain documents and knowledge sources.

**Layer 2 — Data Engineering**

Responsibilities:

- Data ingestion.
- Data validation.
- Data cleaning.
- Data transformation.
- Feature preparation.
- Data storage and management.

Technologies: Python, Pandas, NumPy and SQL.

**Layer 3 — Data Storage**

Responsibilities:

- Store structured and processed datasets.
- Maintain organized data tables.
- Support analytical queries.
- Preserve dataset-level separation and provenance.

Technology: PostgreSQL.

**Layer 4 — Intelligence and Analytics**

This layer contains the analytical and intelligent components:

- Exploratory Data Analysis.
- Business Analytics.
- Demand Forecasting.
- Delivery Delay Prediction.
- Anomaly Detection.
- Inventory Intelligence.
- Seller Performance Analytics.
- Synthetic Supplier Performance Analysis.

Technologies: Pandas, Scikit-learn, XGBoost and Statsmodels, depending on the problem.

**Layer 5 — Optimization Engine**

Responsibilities:

- Inventory optimization.
- Reorder planning.
- Resource allocation.
- Transportation planning.
- Supply chain network optimization.

Technologies: SciPy and OR-Tools, depending on optimization requirements.

**Layer 6 — Generative AI**

The Supply Chain AI Copilot will provide:

- Document-based question answering.
- Retrieval-Augmented Generation (RAG).
- Context-aware responses.
- Supply chain knowledge retrieval.

Potential technologies: LLM APIs, LangChain or LangGraph, embeddings and FAISS or Chroma.

**Layer 7 — Application and API**

Responsibilities:

- Expose model predictions.
- Provide access to analytical services.
- Connect application components.
- Present results to users.

Technologies: FastAPI and Streamlit.

**Layer 8 — Production Engineering**

Responsibilities:

- Model experiment tracking.
- Testing and validation.
- Data and model monitoring.
- Containerization.
- Deployment and maintenance.

Technologies: MLflow, Evidently, Pytest, Docker and Git.

### 14.3 High-Level Data Flow

The proposed system flow is:

1. Data Sources
2. Data Ingestion
3. Data Validation and Cleaning
4. Data Transformation
5. PostgreSQL and Processed Data Storage
6. Analytics, Machine Learning and Optimization
7. Generative AI Integration
8. FastAPI Backend
9. Streamlit Dashboard
10. Monitoring and Maintenance

### 14.4 Architectural Principles

- Modular and reusable components.
- Independent dataset ingestion pipelines.
- Clear separation of raw and processed data.
- Reproducible data and model workflows.
- Controlled integration between datasets.
- CPU-efficient implementation where practical.
- Maintainability and scalability.
- Testing and monitoring throughout development.

### 14.5 Architecture Decision

SCIO will initially use a modular architecture rather than a complex distributed microservices architecture.

Individual modules will be developed, tested and integrated incrementally.

The final architecture may evolve based on implementation requirements and performance observations.

## 15. Technology Selection

### 15.1 Selection Strategy

Technology selection for SCIO will be based on business requirements, computational efficiency, scalability, maintainability, development complexity, and integration capabilities.

The platform will prioritize lightweight, reliable, and industry-relevant technologies. Additional tools and frameworks will only be introduced when they provide measurable technical or business value.

### 15.2 Selected Technology Stack

| Layer | Technology | Purpose | Selection Status |
|---|---|---|---|
| Programming | Python | Core application and ML development | Core |
| Data Processing | Pandas, NumPy | Data manipulation and numerical computation | Core |
| Database | PostgreSQL | Structured data storage and SQL analytics | Core |
| Data Visualization | Matplotlib, Seaborn, Plotly | Exploratory and interactive visualizations | Core |
| Machine Learning | Scikit-learn | Predictive modeling and preprocessing pipelines | Core |
| Gradient Boosting | XGBoost | Advanced tabular prediction tasks | Conditional |
| Time Series Forecasting | Statsmodels | Statistical forecasting models | Core |
| Explainable AI | SHAP | Model interpretation and feature impact analysis | Conditional |
| Optimization | SciPy, OR-Tools | Inventory and supply chain optimization | Core |
| Deep Learning | TensorFlow/Keras | Neural network-based solutions when justified | Conditional |
| Generative AI | LLM APIs | Natural language interaction and reasoning | Core |
| RAG Framework | LangChain / LangGraph | Retrieval and AI workflow orchestration | Conditional |
| Vector Search | FAISS | Semantic document retrieval | Conditional |
| Backend | FastAPI | Model serving and API development | Core |
| Dashboard | Streamlit | Interactive business intelligence interface | Core |
| Experiment Tracking | MLflow | Model experiment and artifact tracking | Core |
| Model Monitoring | Evidently | Data and model performance monitoring | Conditional |
| Testing | Pytest | Automated testing and validation | Core |
| Containerization | Docker | Reproducible application deployment | Core |
| Version Control | Git and GitHub | Source code management and collaboration | Core |

### 15.3 Hardware-Aware Technology Decisions

SCIO development will initially take place on an Intel i3 laptop. Therefore, the implementation will prioritize:

- CPU-friendly machine learning algorithms.
- Efficient Pandas operations and optimized data processing.
- Avoiding unnecessarily large deep learning models.
- Using lightweight embedding models where required.
- Processing large datasets in manageable batches.
- Using cloud-based LLM APIs instead of locally hosting large language models.
- Introducing computationally expensive components only when technically justified.

### 15.4 Technology Selection Principles

The following principles will guide technology adoption:

1. Business Relevance: Every technology must solve a defined project requirement.
2. Computational Efficiency: Solutions must remain practical on available hardware.
3. Modularity: Components should be independently maintainable and replaceable.
4. Reproducibility: Experiments and application environments should be reproducible.
5. Scalability: Architecture should support future expansion.
6. Maintainability: Prefer well-documented and widely adopted technologies.
7. Cost Efficiency: Avoid unnecessary infrastructure and paid services.

### 15.5 Implementation Policy

The selected technology stack represents the proposed implementation plan, not a claim that every component has already been implemented.

Final technology adoption will depend on validation during development. Unnecessary tools will be excluded, and alternative technologies may be considered when justified by technical requirements.

The objective is to build a reliable, efficient, maintainable, and industry-oriented supply chain intelligence platform.

## 16. Project Environment Setup

### 16.1 Development Environment

SCIO development environment has been configured using Anaconda, Conda, Python, and Visual Studio Code.

The project uses a dedicated Conda environment to isolate dependencies and maintain reproducibility.

### 16.2 Verified Environment Configuration

| Component | Version / Configuration | Status |
|---|---|---|
| Operating System | Windows | Verified |
| Anaconda | Installed | Verified |
| Conda | 25.5.1 | Verified |
| Python | 3.11.18 | Verified |
| Conda Environment | scio | Created |
| IDE | Visual Studio Code | Configured |
| JupyterLab | Installed | Verified |
| Jupyter Kernel | scio | Connected |
| Git | 2.56.0.windows.2 | Installed |

### 16.3 Installed Core Python Libraries

| Library | Verified Version |
|---|---|
| Pandas | 3.1.1 |
| NumPy | 2.4.6 |
| Matplotlib | Installed |
| Seaborn | Installed |
| Plotly | Installed |
| Scikit-learn | 1.9.1 |
| XGBoost | 3.2.0 |
| Statsmodels | Installed |
| SciPy | Installed |
| SQLAlchemy | Installed |
| JupyterLab | Installed |
| Pytest | Installed |

### 16.4 Environment Isolation

A dedicated Conda environment named `scio` has been created.

Environment location:

`F:\Anaconda3\envs\scio`

Python executable:

`F:\Anaconda3\envs\scio\python.exe`

All SCIO-specific Python dependencies will be managed within this environment.

### 16.5 IDE and Notebook Integration

Visual Studio Code has been configured to use the SCIO Conda environment.

Jupyter Notebook integration has been successfully tested using the `scio` kernel.

A verification notebook has been created:

`notebooks/00_environment_test.ipynb`

Core Python libraries were successfully imported, and their versions were verified.

### 16.6 Pending Infrastructure Setup

The following infrastructure components have not yet been verified or configured:

- PostgreSQL
- Docker

Their installation and configuration will be addressed during the relevant development phases.

### 16.7 Environment Validation

The development environment passed the initial validation checks:

- Python interpreter verification.
- Conda environment activation.
- Core library import testing.
- VS Code interpreter selection.
- Jupyter kernel connection.
- Notebook execution.

The SCIO development environment is ready for the next implementation phase.

## 17. Project Folder Structure

### 17.1 Current Directory Structure

The SCIO project currently follows an initial directory structure designed to organize datasets, documentation, notebooks, and development configuration.

```text
SCIO/
│
├── .vscode/
├── configs/
├── data/
│   ├── raw/
│   │   ├── automotive/
│   │   ├── inventory/
│   │   ├── store_item_demand/
│   │   └── Olist CSV files
│   ├── interim/
│   └── processed/
│
├── docs/
│   └── 01_PROJECT_FOUNDATION.md
│
├── models/
├── notebooks/
│   ├── 00_environment_test.ipynb
│   ├── 01_olist_dataset_inspection.ipynb
│   ├── 02_store_item_demand_inspection.ipynb
│   ├── 03_inventory_dataset_inspection.ipynb
│   └── 04_automotive_dataset_inspection.ipynb
│
├── reports/
├── src/
├── tests/
├── .gitignore
└── README.md 
```

### 17.2 Directory Responsibilities

| Directory | Responsibility |
|---|---|
| `.vscode/` | VS Code workspace configuration |
| `configs/` | Application, data and model configurations |
| `data/raw/` | Original source datasets |
| `data/interim/` | Intermediate processing outputs |
| `data/processed/` | Cleaned and processed datasets |
| `docs/` | Project and technical documentation |
| `models/` | Trained model artifacts |
| `notebooks/` | Data inspection, experimentation and analysis |
| `reports/` | Analytical reports and evaluation results |
| `src/` | Reusable application and data processing code |
| `tests/` | Unit, integration and validation tests |

`README.md` provides project overview and usage documentation. `.gitignore` defines files and directories excluded from Git tracking.

### 17.3 Dataset Organization

The raw data directory contains four selected datasets:

1. Olist E-Commerce Dataset
2. Store Item Demand Dataset
3. Synthetic Inventory Dataset
4. Automotive Supply Chain Dataset

Original source datasets will be preserved to maintain data traceability and reproducibility.

### 17.4 Notebook Organization

Notebooks are numbered to maintain a logical development sequence.

- `00_environment_test.ipynb`: Development environment validation.
- `01_olist_dataset_inspection.ipynb`: Olist dataset inspection.
- `02_store_item_demand_inspection.ipynb`: Demand dataset inspection.
- `03_inventory_dataset_inspection.ipynb`: Inventory dataset inspection.
- `04_automotive_dataset_inspection.ipynb`: Automotive dataset inspection.

### 17.5 Current and Future Directory Status

The following directories have already been created in the SCIO project:

- `src/`: Reusable application and data processing modules.
- `models/`: Trained model artifacts.
- `reports/`: Analytical reports and evaluation results.
- `tests/`: Automated testing.
- `configs/`: Configuration management.

These directories currently provide the structural foundation for future implementation.

Their internal modules, configuration files, automated tests and production components will be developed incrementally during the relevant project phases.

Additional directories may be introduced when justified by implementation requirements.

### 17.6 Organization Principles

The project directory structure will follow these principles:

1. Separation of raw data and processed data.
2. Separation of experimentation and reusable production code.
3. Modular organization of application components.
4. Clear separation of documentation, models, and reports.
5. Reproducibility and maintainability.
6. Avoiding unnecessary directories and duplicated data.

## 18. Development Strategy

### 18.1 Development Approach

SCIO will follow a systematic, modular, and phase-wise development approach.

Each module will be developed, tested, and validated independently before integration into the overall platform.

The development process will prioritize business relevance, reproducibility, data quality, computational efficiency, and maintainability.

### 18.2 Development Lifecycle

The project will follow these development phases:

| Phase | Development Stage | Expected Deliverable |
|---|---|---|
| 1 | Project Foundation | Validated business requirements and architecture |
| 2 | Dataset Research | Selected datasets and documented limitations |
| 3 | Data Engineering | Data ingestion, validation, transformation, and SQL workflows |
| 4 | Exploratory Data Analysis | Statistical analysis and business insights |
| 5 | Feature Engineering | Validated features and preprocessing pipelines |
| 6 | Machine Learning | Predictive models for supply chain problems |
| 7 | Model Evaluation | Performance evaluation and error analysis |
| 8 | Inventory Optimization | Optimization models and decision recommendations |
| 9 | Generative AI and RAG | Supply Chain AI Copilot |
| 10 | Backend Development | FastAPI-based application services |
| 11 | Dashboard Development | Interactive Streamlit interface |
| 12 | Testing and Integration | Validated integrated application |
| 13 | Containerization and Deployment | Reproducible deployment setup |
| 14 | Monitoring and Documentation | Monitoring workflows and technical documentation |

### 18.3 Modular Development Strategy

SCIO will be divided into independently manageable functional modules:

1. Data Engineering and SQL Module
2. Demand Forecasting Module
3. Delivery Delay Prediction Module
4. Anomaly Detection Module
5. Inventory Intelligence Module
6. Inventory Optimization Module
7. RAG-based Supply Chain AI Copilot
8. Backend and Dashboard Module

Each module will have clearly defined inputs, outputs, processing logic, and validation criteria.

### 18.4 Validation Strategy

Every development phase must pass its relevant validation checks before moving forward.

Examples include:

- Data Engineering: Schema validation, missing values, duplicate checks, and referential integrity.
- EDA: Statistical consistency and documented business insights.
- Feature Engineering: Correct transformations and leakage prevention.
- Machine Learning: Baseline comparison, cross-validation, and appropriate evaluation metrics.
- Forecasting: Time-aware validation and comparison against baseline forecasts.
- Optimization: Constraint validation and feasibility checks.
- Generative AI: Retrieval relevance and answer-grounding evaluation.
- Backend: API functionality and input/output validation.
- Deployment: Environment reproducibility and application health checks.

### 18.5 Reproducibility and Data Governance

The project will maintain reproducibility through:

- Dedicated and isolated development environments.
- Documented package dependencies.
- Version control using Git.
- Dataset source and license documentation.
- Consistent data processing pipelines.
- Experiment tracking where applicable.
- Clear separation of raw and processed datasets.

### 18.6 Machine Learning Engineering Standards

Machine learning development will follow these principles:

1. Establish baseline models before advanced modeling.
2. Use appropriate train, validation, and test strategies.
3. Prevent data leakage during preprocessing and feature engineering.
4. Select evaluation metrics according to business objectives.
5. Perform error analysis and model interpretation.
6. Avoid reporting fabricated or unverified performance metrics.
7. Document model assumptions and limitations.

### 18.7 Computational Efficiency

Development will initially target CPU-friendly implementations suitable for the available Intel i3 hardware.

Computationally expensive algorithms and deep learning architectures will only be introduced when justified by the problem requirements.

Large-scale workloads may be considered for external compute resources when necessary.

### 18.8 Integration Strategy

Individual modules will first be developed and validated independently.

After successful validation, modules will be integrated through well-defined interfaces and shared data contracts.

Integration will preserve modularity and prevent unnecessary dependencies between components.

### 18.9 Continuous Improvement

SCIO will follow an iterative improvement process.

Model performance, data quality, business relevance, system reliability, and computational efficiency will be evaluated throughout development.

Technical decisions may be revised when experimental evidence or changing requirements justify improvements.