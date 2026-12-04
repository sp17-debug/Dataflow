DataFlow Analytics Platform

A portfolio-grade, enterprise-style data engineering platform demonstrating the complete lifecycle of data end to end:

Source Data -> Ingestion -> Raw Zone -> Validation -> Transformation -> Warehouse -> Analytics & ML Insights -> Monitoring -> Documentation

Runnable via Docker Compose or a single local runner script.

---

## ARCHITECTURE & DATA FLOW

1. Ingestion & Raw Zone: Files uploaded via the UI or pulled from simulated API sources land in the MinIO or AWS S3 raw zone under a timestamped path (raw/yyyy/mm/dd//) and are registered in the dataset catalog.


2. Orchestration & PySpark ETL: Every 2 minutes, the Airflow ingestion DAG picks up pending datasets and runs the PySpark transformation pipeline: normalize -> trim -> deduplicate -> drop empty rows -> type-cast -> validate (counting invalid rows as rejected).


3. Staged & Star Schema Warehouse: Clean data is written as staged Parquet and loaded into a PostgreSQL staging table. Datasets matching the sales schema contract flow onward into the star schema (fact_sales at line grain, fact_orders at order grain, dim_date, dim_product Type 1, dim_customer SCD Type 2, and dim_region).


4. Reporting & Alerting: Every run records row metrics and a 0-100 data-quality report in pipeline_runs. An hourly DAG refreshes reporting materialized views, while a daily DAG checks for failed runs or low quality scores and dispatches webhook alerts.



---

## CORE MODULES

* Data Sources: Sample datasets (sales, customers, products, orders, payments, web events), CSV/JSON/XLSX file uploads, and simulated API ingestion (POST /datasets/ingest-api).


* Concurrent Ingestion: Async asyncio orchestrator executing 3 mock sources in parallel (asyncio.gather) with SHA-256 deduplication and source health tracking.


* Raw & Staged Storage: Immutable raw zone and curated Parquet staged zone backed by MinIO (local S3-compatible) or AWS S3.


* Data Validation: Schema contract enforcement, null checks, duplicate detection, date/amount validation, and per-run quality scoring (Passed / Warning / Failed).


* Transformation: PySpark cleaning, column/type standardization, and idempotent re-runs.


* Data Warehouse: Star schema (fact_sales, fact_orders, dim_customer SCD2, dim_product, dim_date, dim_region), Alembic migrations, and materialized reporting views.


* Orchestration: 3 Airflow DAGs (dataset ingestion, hourly reporting refresh, daily quality monitor) with retries and webhook failure alerts.


* Backend API: Async FastAPI REST v1 with JWT authentication, Admin/Analyst RBAC, pagination, profiling, and explainable ML insights.


* Frontend UI: 12-page React SPA covering Overview, Catalog, Dataset Detail (7 tabs), Runs, Quality, Warehouse Explorer, Lineage, Logs, Monitoring, ML Insights, Audit, and Users.


* Observability: Structured logging (structlog), run durations, proxied Airflow task logs, retry counters, and Slack-compatible failure webhooks.



---

## DATASET ANALYTICS & ML INSIGHTS

Selecting any dataset in the catalog opens a Dataset Detail Dashboard computed dynamically from the ingested data:

* Overview: Row/column counts, missing/duplicate metrics, auto-generated natural-language summary, metadata, and latest quality score.
* Statistics: Numeric column histograms, categorical top-value frequencies, and daily-volume trends over date columns.
* ML Insights (Explainable):
* Anomaly Detection: Z-score and IQR fences per numeric column, plus daily-volume anomalies along time axes.
* Forecasting: Moving average and linear trend projections over daily aggregates.
* Correlations & Feature Importance: Pearson correlation matrix with strong-pair highlights and target-column ranking (|Pearson r|).
* Data Drift: Schema, dtype, null-ratio shifts, and row-count changes between the two most recent ingestions.
* Cleaning Recommendations: Severity-ranked remediation actions.


* Data Quality, Schema, Preview & Lineage: Historical quality score trends, column completeness, inferred data types, 50-row sample preview, and end-to-end lineage graph.



---

## TECH STACK

* Frontend: React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, Recharts
* Backend API: FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Alembic, JWT (Admin/Analyst RBAC)
* Analytics / ML: pandas, NumPy (z-score, IQR, moving-average forecast, Pearson), statsmodels
* Orchestration: Apache Airflow 2.9 (LocalExecutor, TaskFlow API, dynamic task mapping)
* Processing: PySpark 3.5 (runs local[*] by default or via optional standalone cluster profile)
* Warehouse & Cache: PostgreSQL 18 (staging + star schema + materialized views), Redis 7
* Object Storage: MinIO (S3-compatible) / AWS S3 (boto3)
* Infrastructure: Docker Compose, GitHub Actions CI



---

## QUICK START

Option 1: Full Stack with Docker Compose (Recommended)
Prerequisites: Docker Desktop (8 GB RAM recommended) and Python 3.11+ (for the demo script).

git clone  && cd dataflow-analytics-platform
cp .env.example .env
docker compose up -d --build

Once docker compose ps reports all services healthy (~2 minutes on first boot), access:

* Web Dashboard: http://localhost:3000
Default Credentials: admin@dataflow.local / admin123! (or analyst@dataflow.local / analyst123!)
* API Docs (Swagger): http://localhost:8000/docs
* Apache Airflow: http://localhost:8080
Default Credentials: airflow / airflow123!
* MinIO Console: http://localhost:9001
Default Credentials: dataflow / dataflow_dev_password

Run the End-to-End Demo:
python scripts/run_demo.py

This script authenticates, uploads sample datasets from data/samples/, pulls a batch from the simulated Sales Orders API, waits for Airflow processing, and prints live warehouse and ML metrics.

Note: The Q1 sales sample intentionally includes 12 duplicate rows and 3 invalid rows (impossible date, negative quantity, missing key) to demonstrate deduplication and rejection metrics in the quality report.

Option 2: Local One-Click Runner (Backend + Frontend)
If running the FastAPI backend and React frontend directly on your host machine (with virtual environment configured in backend/.venv):

* Windows: run.bat
* Cross-Platform (Python): python run.py

This starts FastAPI on [http://127.0.0.1:8000](https://www.google.com/search?q=http://127.0.0.1:8000), seeds demo datasets, launches the Vite dev server on http://localhost:5173, and automatically opens the dashboard in your browser.

---

## CONFIGURATION

Copy .env.example to .env and customize as needed (never commit .env):

* ENVIRONMENT: dev | prod
* JWT_SECRET: Secret key for signing JWT tokens (change in production)
* SEED_DEMO_USERS: Seeds default admin and analyst accounts on first boot (true/false)
* STORAGE_BACKEND: Object storage driver (minio for local dev | s3 for AWS S3)
* S3_ENDPOINT_URL: MinIO endpoint (omit or point to AWS when STORAGE_BACKEND=s3)
* SPARK_MASTER_URL: PySpark master (local[*] or spark://spark-master:7077 with --profile spark-cluster)
* ALERT_WEBHOOK_URL: Slack-compatible webhook URL for pipeline failure and quality alerts
* VITE_API_BASE_URL: Backend API base URL consumed by the frontend

To enable the optional standalone Spark cluster in Docker Compose:
docker compose --profile spark-cluster up -d

---

## REPOSITORY STRUCTURE

* backend/: FastAPI application (clean architecture) with app/api, app/ingestion, app/services, app/repositories, app/models, app/schemas, alembic, and tests
* frontend/: React 18 + TypeScript + Vite + Tailwind CSS SPA
* airflow/: Custom Airflow image and 3 DAGs (ingestion, reporting, quality)
* spark-jobs/: PySpark ETL package (dataflow_etl), runner, and tests
* docker/: PostgreSQL initialization scripts
* data/samples/: Sample CSV/JSON datasets (sales, customers, products, orders, etc.)
* scripts/: Sample data generator and end-to-end demo runner
* docker-compose.yml: Full containerized stack definition
* run.py & run.bat: Local one-click Python launcher and Windows batch wrapper



---

## RUNNING TESTS

* Backend unit & API tests:
cd backend && pip install -r requirements-dev.txt && pytest
* PySpark ETL tests (requires Java 11+):
cd spark-jobs && pip install -r requirements.txt pytest && pytest
* Frontend typecheck & production build:
cd frontend && npm install && npm run build
