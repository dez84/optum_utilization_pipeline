# 🏥 OptumOps Utilization Ingestion Pipeline & Analytics Engine

An end-to-end operational data engineering and business intelligence solution designed to ingest raw, un-normalized healthcare utilization data, enforce relational structural validation rules, isolate transactional anomalies, and deliver data-quality reporting.

## 🚀 Project Overview & Architecture

This solution replicates the logic of an enterprise SSIS/Alteryx workflow using a programmatic Python-based ETL pipeline combined with a high-performance local relational analytics warehouse (**DuckDB**). The validated schema is then exposed via an interactive business intelligence platform (**Streamlit**) to deliver descriptive and operational analytics for stakeholders.

### 🏗️ Relational Schema Design
Data is structurally normalized from disparate source records into an optimized dimensional star schema:
*   `utilization_fact`: Centered on healthcare transaction granularities (`claim_id`, volumes, reimbursements, SLA speeds).
*   `provider_dim`: Houses provider demographics, medical specialty groupings, and insurance network parameters.
*   `facility_dim`: Tracks regional operations and geographic delivery metrics.

---

## 🛠️ Inbound Data Quality Guardrails (ETL Engine)

The core manipulation script runs programmatic data quality profiling rules before relational loading to protect downstream reporting from corruption:
1.  **Structural Normalization:** Trims hidden whitespace artifacts and enforces strict datatype formatting rules.
2.  **Financial Boundary Validations:** Flags and isolates transactions containing negative or impossible financial reimbursement metrics.
3.  **Operational SLA Bounds Check:** Identifies claims exceeding realistic operational cycle parameters (e.g., raw processing delays greater than 180 days).
4.  **Referential Integrity Verification:** Catches and quarantines orphaned transactions with missing or un-mapped dimensions.

> **Defensive Architecture Note:** Records failing any automated quality criteria are gracefully isolated into a dedicated `quarantined_claims_log.csv` file for audit review, while 100% verified data is loaded to the warehouse.

---

## 💻 Technical Setup & Deployment

### 1. Prerequisites
Ensure you have Python 3.10+ installed. Clone the repository, navigate to the root directory, and initialize a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

2. Execute Data Generation & Ingestion
Simulate inbound unstructured provider activity and process files through the validation engine:

# Generate the raw datasets with operational anomalies
python generate_data.py

# Run the automated cleaning, validation, and relational-loading pipeline
python pipeline.py

3. Launch the Executive BI Dashboard
Spin up the local analytics application to review interactive data visualizations, utilization metrics, and the auditable master registry:


streamlit run dashboard.py