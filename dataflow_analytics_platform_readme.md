# DataFlow Analytics Platform

A portfolio-grade, enterprise-style **data engineering and analytics platform** demonstrating the complete lifecycle of data end-to-end:

**Source Data → Ingestion → Raw Zone → Validation → Transformation → Warehouse → Analytics & ML Insights → Monitoring**

---

## Architecture

```mermaid
flowchart LR
    subgraph Sources["Data Sources"]
        S1[CSV / JSON / XLSX Uploads]
        S2[Simulated API Sources<br/>Sales · Payments · Web Events]
    end

    subgraph UI["Frontend (React + TypeScript + Tailwind)"]
        A[Overview · Catalog · Runs · Quality<br/>Warehouse · Lineage · Logs · ML]
    end

    subgraph API["Backend (FastAPI)"]
        B[REST API v1<br/>JWT Auth · RBAC · Pagination]
        P[Profiling + ML Insights<br/>pandas · z-score/IQR · Forecasts]
    end

    subgraph Storage["Object Storage (MinIO / AWS S3)"]
        C[(Raw Zone<br/>raw/yyyy/mm/dd/…)]
        D[(Staged Zone<br/>Parquet)]
    end

    subgraph Orchestration["Apache Airflow"]
        E[dataset_ingestion · every 2 min]
        E2[reporting_refresh · hourly]
        E3[data_quality_monitor · daily]
    end

    subgraph Spark["PySpark ETL"]
        F[Clean · Dedup · Type Cast · Validate]
    end

    subgraph PG["PostgreSQL"]
        G[(App Metadata<br/>datasets · pipeline_runs · quality)]
        H[(Staging Schema)]
        I[(Warehouse Star Schema<br/>fact_sales · fact_orders<br/>dim_date · dim_product<br/>dim_customer SCD2 · dim_region)]
        J[(Reporting Matviews<br/>rpt_daily/category/region_revenue)]
    end

    S1 -->|Upload| B
    S2 -->|Pull| B
    A -->|REST| B
    B -->|Raw Files| C
    B --> G
    B --> P
    P -->|Reads Raw| C
    E -->|Finds Pending| G
    E --> F
    F -->|Reads| C
    F -->|Writes Parquet| D
    F -->|Loads| H
    H -->|SQL Set-Based Load| I
    E2 -->|Refresh| J
    E3 -->|Alerts| G
    B -->|Dashboard Queries| I
```

### End-to-End Data Flow
1. **Ingestion & Raw Zone:** Files uploaded via the UI or pulled from simulated API sources land in MinIO/S3 under a timestamped raw path (`raw/yyyy/mm/dd/<dataset-id>/<file>`) and are registered in the catalog.
2. **Orchestration & PySpark ETL:** Every 2 minutes, Airflow picks up pending datasets and runs a PySpark job (`normalize → trim → deduplicate → drop empty rows → type-cast → validate`). Invalid rows are counted as rejected.
3. **Staged & Star Schema Warehouse:** Clean data is written as staged Parquet and loaded into a PostgreSQL staging schema. Sales-contract datasets flow into a star schema (`fact_sales`, `fact_orders`, `dim_date`, `dim_product`, `dim_customer` with **SCD Type 2**, and `dim_region`).
4. **Quality, Reporting & Alerts:** Every run logs status, row counts, and a 0–100 data quality score. Hourly DAGs refresh materialized reporting views; daily DAGs monitor quality thresholds and trigger webhook alerts.

---

## Key Features

- **Concurrent Ingestion Engine:** Uses Python `asyncio.gather` to ingest from multiple sources (`Sales Orders API`, `Payments Provider API`, `Web Analytics Export`) in parallel, reducing latency by ~45–50% while tracking per-source health (`healthy`, `degraded`, `failed`).
- **Explainable Dataset Analytics & ML Insights:** Computed directly on ingested raw files (cached per dataset version):
  - **Statistics:** Numeric histograms, categorical top-value frequencies, and daily volume trends.
  - **ML Insights:** Z-score & IQR anomaly detection, moving-average + linear trend forecasting, Pearson correlation matrix, feature importance, and schema/null-ratio **data drift** detection.
- **Enterprise Governance:** Full lineage tracking, run history with durations/retries, audit logs, and role-based access control (`admin` vs. `analyst`).
- **Pluggable Object Storage:** Defaults to local **MinIO** (`STORAGE_BACKEND=minio`) with zero external keys required, and switches cleanly to **AWS S3** (`STORAGE_BACKEND=s3`).

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, Recharts |
| **Backend API** | FastAPI, Pydantic v2, SQLAlchemy 2.0 (Async), Alembic, JWT Auth |
| **Analytics & ML** | pandas, NumPy, statsmodels |
| **Orchestration** | Apache Airflow 2.9 (`LocalExecutor`, TaskFlow API) |
| **Processing** | PySpark 3.5 |
| **Database** | PostgreSQL 18 (Metadata, Staging, Star Schema Warehouse, Materialized Views) |
| **Storage & Cache** | MinIO (S3-compatible), Redis 7 |
| **Infrastructure** | Docker Compose, GitHub Actions CI |

---

## Quick Start

### Option 1: Full Stack via Docker Compose (Recommended)
Prerequisites: **Docker Desktop** (8 GB RAM recommended).

1. **Clone and configure environment variables:**
   ```bash
   git clone <repo-url>
   cd dataflow-analytics-platform
   cp .env.example .env
   ```
2. **Start all services:**
   ```bash
   docker compose up -d --build
   ```
3. **Access the services** (allow ~2 minutes on first boot for database migrations and Airflow initialization):

| Service | URL | Default Credentials |
| :--- | :--- | :--- |
| **Web Dashboard** | http://localhost:3000 | `admin@dataflow.local` / `admin123!` *(or `analyst@dataflow.local` / `analyst123!`)* |
| **API OpenAPI Docs** | http://localhost:8000/docs | — |
| **Apache Airflow** | http://localhost:8080 | `airflow` / `airflow123!` |
| **MinIO Console** | http://localhost:9001 | `dataflow` / `dataflow_dev_password` |

*(Optional)* To run PySpark on a standalone cluster instead of `local[*]` inside Airflow:
```bash
docker compose --profile spark-cluster up -d
# Set SPARK_MASTER_URL=spark://spark-master:7077 in .env
```

### Option 2: Local One-Click Runner (No Docker Required for UI/API)
If you have Python 3.11+ and Node.js installed locally with a virtual environment in `backend/.venv`:

```bash
python run.py
```
This automatically starts the FastAPI backend (`http://127.0.0.1:8000`), seeds sample datasets and ML insights, starts the Vite frontend (`http://localhost:5173`), and opens your default browser.

---

## Running the End-to-End Demo

Populate the platform with sample files (`data/samples/`) and simulated API batches:

```bash
python scripts/run_demo.py
```

This script authenticates, uploads sample datasets, triggers API ingestion, waits for pipeline completion, and prints warehouse metrics.
> **Note:** The sample sales dataset intentionally includes duplicate and malformed records (negative quantities, invalid dates, missing keys) to demonstrate pipeline deduplication, rejection metrics, and quality scoring.

---

## Configuration

All settings are managed via `.env` (see `.env.example` for full documentation):

| Variable | Default | Description |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `dev` | Runtime mode (`dev` \| `prod`) |
| `JWT_SECRET` | `change-me...` | Secret key for signing JWT tokens (**change in production**) |
| `SEED_DEMO_USERS` | `true` | Seeds default admin and analyst accounts on startup |
| `STORAGE_BACKEND` | `minio` | `minio` for local S3-compatible storage or `s3` for AWS S3 |
| `S3_ENDPOINT_URL` | `http://minio:9000` | Object storage endpoint URL |
| `SPARK_MASTER_URL` | `local[*]` | Spark execution target (`local[*]` or `spark://spark-master:7077`) |
| `ALERT_WEBHOOK_URL` | *(empty)* | Optional Slack-compatible webhook URL for pipeline failure alerts |

---

## Repository Structure

```text
├── backend/               # FastAPI application (Clean Architecture)
│   ├── app/api/           # REST routers, auth guards, dependency injection
│   ├── app/services/      # Domain logic (ingestion, profiling, ML insights, quality)
│   ├── app/repositories/  # Async SQLAlchemy data access layer
│   ├── app/models/        # ORM models & Pydantic schemas
│   ├── alembic/           # Database & warehouse schema migrations
│   └── tests/             # Pytest unit & integration tests
├── frontend/              # React + TypeScript + Tailwind SPA
├── airflow/               # Airflow Dockerfile & DAGs (ingestion, reporting, quality)
├── spark-jobs/            # PySpark ETL package (dataflow_etl) & tests
├── docker/                # PostgreSQL initialization scripts
├── data/samples/          # Sample CSV/JSON datasets for testing & demos
├── scripts/               # Data generators & end-to-end demo runner
├── run.py                 # Local one-click launcher script
└── docker-compose.yml     # Full containerized stack definition
```

---

## Testing

```bash
# Backend unit & API tests
cd backend && pip install -r requirements-dev.txt && pytest

# PySpark ETL transformation tests (requires Java 11+)
cd spark-jobs && pip install -r requirements.txt pytest && pytest

# Frontend typecheck & production build
cd frontend && npm install && npm run build
```