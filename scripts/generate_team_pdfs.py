"""Script to generate 5 separate, professional PDF role guides for each student.
Uses ReportLab to create styled, clear, multi-page PDFs.
"""
import os
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and render total page count."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))

        # Header rule & text (pages > 1)
        if self._pageNumber > 1:
            self.setStrokeColor(colors.HexColor("#E2E8F0"))
            self.setLineWidth(0.5)
            self.line(36, letter[1] - 30, letter[0] - 36, letter[1] - 30)
            self.drawString(36, letter[1] - 25, "DataFlow Analytics Platform — Team Member Guide")
            self.drawRightString(letter[0] - 36, letter[1] - 25, f"Member Role Documentation")

        # Footer
        self.setStrokeColor(colors.HexColor("#E2E8F0"))
        self.setLineWidth(0.5)
        self.line(36, 36, letter[0] - 36, 36)
        self.drawString(36, 24, "Auto-DataFlow Analytics Platform | Academic Team Contribution Project")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(letter[0] - 36, 24, page_str)
        self.restoreState()


def get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="DocTitle",
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1E3A8A"),
    ))
    styles.add(ParagraphStyle(
        name="DocSubTitle",
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#4F46E5"),
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeader",
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="BodyTextCustom",
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="BodyTextBold",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
    ))
    styles.add(ParagraphStyle(
        name="CalloutText",
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
    ))
    styles.add(ParagraphStyle(
        name="CodePath",
        fontName="Courier-Bold",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#1E3A8A"),
    ))
    styles.add(ParagraphStyle(
        name="QuestionText",
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="AnswerText",
        fontName="Helvetica",
        fontSize=9,
        leading=13.5,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    ))

    return styles


def make_callout(title, text, styles, bg_color="#F8FAFC", border_color="#CBD5E1", title_color="#1E3A8A"):
    p_title = Paragraph(f"<b><font color='{title_color}'>{title}</font></b>", styles["BodyTextBold"])
    p_body = Paragraph(text, styles["CalloutText"])
    t = Table([[p_title], [p_body]], colWidths=[letter[0] - 72])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg_color)),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor(border_color)),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 8),
    ]))
    return t


def build_pdf_member_1(output_path):
    styles = get_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44,
    )
    story = []

    # Title Banner
    story.append(Paragraph("MEMBER 1: DATA INGESTION & CLOUD STORAGE", styles["DocTitle"]))
    story.append(Paragraph("Role: Data Ingestion & Storage Infrastructure Engineer | Project: DataFlow Analytics Platform", styles["DocSubTitle"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4F46E5"), spaceAfter=10))

    # In Simple Terms
    story.append(make_callout(
        "YOUR ROLE IN SIMPLE TERMS",
        "You are the <b>data collector and gatekeeper</b> for the entire platform. External data exists across many "
        "places (sales APIs, bank payment APIs, web traffic logs). If you fetch them one after another, the system is slow and lags. "
        "Your job is to pull all these data sources <b>concurrently (at the exact same time)</b> using Python asynchronous programming, "
        "monitor whether each source is healthy or failing, and deposit the incoming data safely into object storage (like AWS S3 or MinIO).",
        styles, bg_color="#EEF2FF", border_color="#C7D2FE", title_color="#4338CA"
    ))
    story.append(Spacer(1, 10))

    # Why It Matters
    story.append(make_callout(
        "WHY YOUR WORK MATTERS TO THE TEAM",
        "Without your module, no data enters the system. Your teammate (Member 2) cannot clean data, Member 3 has nothing to store in the warehouse, "
        "Member 4 has no data to run ML forecasts on, and Member 5's dashboard would be empty. Furthermore, your concurrent execution cuts "
        "ingestion wall-clock time by ~50% compared to sequential fetching.",
        styles, bg_color="#ECFDF5", border_color="#A7F3D0", title_color="#065F46"
    ))
    story.append(Spacer(1, 10))

    # Codebase Ownership
    story.append(Paragraph("Your Exact Files in the Repository", styles["SectionHeader"]))
    files_data = [
        [Paragraph("File Path", styles["BodyTextBold"]), Paragraph("What It Does & Why You Own It", styles["BodyTextBold"])],
        [
            Paragraph("backend/app/ingestion/orchestrator.py", styles["CodePath"]),
            Paragraph("The orchestrator that runs multiple source tasks simultaneously using <code>asyncio.gather</code> and measures execution timing.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/ingestion/source_adapters.py", styles["CodePath"]),
            Paragraph("Contains the 3 mock data sources: Sales Orders API, Payments Provider API, and Web Analytics Export with simulated network latency.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/ingestion/health.py", styles["CodePath"]),
            Paragraph("Tracks the real-time health of each source: response time, consecutive errors, and status ('healthy', 'degraded', 'failed').", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/services/storage.py", styles["CodePath"]),
            Paragraph("The unified storage abstraction. Allows saving files to AWS S3 (via boto3), local MinIO, or local disk without code changes.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/tests/test_concurrent_ingestion.py", styles["CodePath"]),
            Paragraph("Automated test suite proving measurable concurrency (temporal overlap and wall-clock < sequential sum).", styles["BodyTextCustom"])
        ],
    ]
    t_files = Table(files_data, colWidths=[200, letter[0] - 272])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_files)
    story.append(Spacer(1, 10))

    # Key Concepts
    story.append(Paragraph("Key Technical Concepts You Need to Know", styles["SectionHeader"]))
    story.append(Paragraph("<b>1. Asynchronous Concurrency (asyncio.gather):</b> Standard Python waits for one network request to finish before starting the next. With <code>asyncio.gather(..., return_exceptions=True)</code>, all 3 requests start immediately. While one task waits for network bytes, the CPU works on another. If Payments API fails, it does not crash Sales or Web Analytics.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>2. Temporal Overlap & Concurrency Proof:</b> How do you prove it's concurrent? We measure the start and end timestamp of each task. In our tests, the latest task's start time happens <i>before</i> the earliest task's completion time — proving they ran simultaneously.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>3. Pluggable Storage (AWS S3 & MinIO):</b> We wrote a clean Python Protocol (Interface) <code>StorageBackend</code> with methods: <code>upload_raw</code>, <code>get_raw</code>, <code>delete_raw</code>. Setting <code>STORAGE_BACKEND=s3</code> talks to real Amazon S3; setting <code>STORAGE_BACKEND=local</code> saves to disk.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>4. Source Health & Circuit Tracking:</b> When external APIs become slow or throw HTTP 500 errors, our health tracker increments consecutive failures and flags status as 'degraded' or 'failed', alerting downstream services.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Step-by-Step Demo
    story.append(Paragraph("Step-by-Step: What to Show in Your Project Demo", styles["SectionHeader"]))
    story.append(Paragraph("1. Open the web app (<b>http://localhost:5173</b>) and log in as <code>admin@dataflow.local</code>.", styles["BodyTextCustom"]))
    story.append(Paragraph("2. Scroll to the <b>Concurrent Data Ingestion Pipeline</b> section on the Dashboard.", styles["BodyTextCustom"]))
    story.append(Paragraph("3. Click the <b>'Run All Sources'</b> button. Point out to your evaluators that all 3 sources (Sales, Payments, Web Analytics) execute simultaneously.", styles["BodyTextCustom"]))
    story.append(Paragraph("4. Show the <b>Wall-Clock vs. Sequential Sum</b> metrics: e.g., Sequential Sum is ~1,300 ms, but actual elapsed time was ~680 ms (~48% faster!).", styles["BodyTextCustom"]))
    story.append(Paragraph("5. Check the <b>'Simulate Failure (Payments API)'</b> box and click 'Run All Sources' again. Show that the run completes with <b>PARTIAL_SUCCESS</b> status — Sales and Web data are saved safely even when Payments fails.", styles["BodyTextCustom"]))
    story.append(Paragraph("6. Show the <b>Source Health</b> table: Payments API now displays status: <i>Failed</i> with an error message.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Viva Questions & Answers
    story.append(Paragraph("Top 5 Viva / Interview Questions & Ready Answers", styles["SectionHeader"]))

    qas = [
        ("Q1: What is the difference between concurrency and parallelism?",
         "A1: Concurrency is dealing with lots of things at once (e.g., waiting for multiple network requests without blocking the event loop), whereas parallelism is doing lots of things at the exact same time on multiple CPU cores. We use asyncio concurrency for high-efficiency I/O network operations."),
        ("Q2: Why use asyncio.gather with return_exceptions=True?",
         "A2: Normally, if one coroutine in gather throws an unhandled exception, the entire gather call fails and crashes all other tasks. With return_exceptions=True, successful tasks return their data while failed tasks return the Exception object, allowing graceful partial success."),
        ("Q3: Why store raw files in S3/MinIO instead of directly in the PostgreSQL database?",
         "A3: Storing large CSV/JSON files directly in relational tables causes database bloat and high backup costs. S3 object storage is designed for immutable raw data lakes at low cost, keeping the database clean for structured relational queries."),
        ("Q4: How does your storage adapter support both local development and AWS cloud?",
         "A4: We built a unified StorageService using the Strategy pattern. By reading the STORAGE_BACKEND environment variable, it switches between S3StorageBackend (using boto3) and LocalStorageBackend without changing a single line of business logic."),
        ("Q5: How does your module hand off data to Member 2 (ETL)?",
         "A5: After downloading raw payloads, my orchestrator saves them into the raw zone with timestamped keys (raw/yyyy/mm/dd/...) and creates an entry in the datasets table. Member 2's ETL reads this raw file key to begin cleaning."),
    ]
    for q, a in qas:
        story.append(Paragraph(q, styles["QuestionText"]))
        story.append(Paragraph(a, styles["AnswerText"]))

    doc.build(story, canvasmaker=NumberedCanvas)


def build_pdf_member_2(output_path):
    styles = get_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44,
    )
    story = []

    # Title Banner
    story.append(Paragraph("MEMBER 2: ETL PIPELINE & DATA QUALITY", styles["DocTitle"]))
    story.append(Paragraph("Role: ETL Pipeline & Data Quality Framework Engineer | Project: DataFlow Analytics Platform", styles["DocSubTitle"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4F46E5"), spaceAfter=10))

    # In Simple Terms
    story.append(make_callout(
        "YOUR ROLE IN SIMPLE TERMS",
        "You are the <b>cleaner and inspector</b> of the data pipeline. Real-world data is dirty: it contains duplicate entries, "
        "negative prices, impossible dates, and missing names. If dirty data reaches the warehouse or reports, executives make wrong decisions. "
        "Your job is to take raw files from Member 1, normalize column names and dates, eliminate duplicates using <b>cryptographic SHA-256 fingerprinting</b>, "
        "filter out corrupt rows, and generate an automated <b>Data Quality Score (0 to 100)</b>.",
        styles, bg_color="#EEF2FF", border_color="#C7D2FE", title_color="#4338CA"
    ))
    story.append(Spacer(1, 10))

    # Why It Matters
    story.append(make_callout(
        "WHY YOUR WORK MATTERS TO THE TEAM",
        "There is a famous saying in software: <i>'Garbage in, garbage out'</i>. If you don't clean the data, Member 3's warehouse star schema "
        "will corrupt financial summaries, and Member 4's machine learning models will produce flawed predictions. Your pipeline guarantees high data trust.",
        styles, bg_color="#ECFDF5", border_color="#A7F3D0", title_color="#065F46"
    ))
    story.append(Spacer(1, 10))

    # Codebase Ownership
    story.append(Paragraph("Your Exact Files in the Repository", styles["SectionHeader"]))
    files_data = [
        [Paragraph("File Path", styles["BodyTextBold"]), Paragraph("What It Does & Why You Own It", styles["BodyTextBold"])],
        [
            Paragraph("backend/app/ingestion/deduplicator.py", styles["CodePath"]),
            Paragraph("Generates deterministic SHA-256 cryptographic hashes from record payloads and filters duplicate records within and across runs.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/ingestion/normalizer.py", styles["CodePath"]),
            Paragraph("Cleans raw data: converts column names to snake_case, trims strings, and standardizes dates to UTC ISO-8601.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("spark-jobs/dataflow_etl/cleaning.py", styles["CodePath"]),
            Paragraph("PySpark transformation logic: casting types, dropping fully empty rows, and validating schema contracts.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("spark-jobs/dataflow_etl/quality.py", styles["CodePath"]),
            Paragraph("Calculates the data quality score (0–100), records rejected rows, and computes completeness metrics per column.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/services/quality.py", styles["CodePath"]),
            Paragraph("Backend API service that queries quality reports, score histories, and dataset lineage for Member 5's frontend.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("spark-jobs/tests/test_cleaning.py & test_quality.py", styles["CodePath"]),
            Paragraph("Unit test suites verifying that duplicates and invalid rows are properly caught and scored.", styles["BodyTextCustom"])
        ],
    ]
    t_files = Table(files_data, colWidths=[210, letter[0] - 282])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_files)
    story.append(Spacer(1, 10))

    # Key Concepts
    story.append(Paragraph("Key Technical Concepts You Need to Know", styles["SectionHeader"]))
    story.append(Paragraph("<b>1. SHA-256 Deduplication:</b> Instead of slow comparisons across many database columns, we take all fields in a record, sort them deterministically, serialize to JSON, and compute an SHA-256 hash. If two records produce the exact same 64-character hex hash, the second one is a duplicate and is discarded.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>2. Data Normalization:</b> Real-world data arrives as 'Order Date', 'ORDER_DATE', or 'order-date'. We normalize all headers into clean <code>snake_case</code>, trim whitespace ('  John  ' -> 'John'), and cast timestamps to UTC ISO-8601 strings.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>3. The 0–100 Quality Score Formula:</b> We score datasets based on deductions: starting from 100 points, we deduct points for duplicate rows, null values in essential columns, and invalid format errors. Datasets scoring >80 are Passed, 60-79 are Warning, and <60 are Failed.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>4. Rejected Rows Isolation:</b> When a row has an impossible date ('2099-99-99') or negative quantity, we do not crash the pipeline. We count it as <i>rejected</i>, increment the rejected counter, and load only valid rows into staging.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Step-by-Step Demo
    story.append(Paragraph("Step-by-Step: What to Show in Your Project Demo", styles["SectionHeader"]))
    story.append(Paragraph("1. In the web app, navigate to the <b>Data Quality</b> page from the left sidebar.", styles["BodyTextCustom"]))
    story.append(Paragraph("2. Show the platform-wide quality table: point out that each dataset has an exact score, row count, duplicate count, and rejected count.", styles["BodyTextCustom"]))
    story.append(Paragraph("3. Click on <b>'Sales Q1 2026'</b> dataset and open the <b>Data Quality tab</b>.", styles["BodyTextCustom"]))
    story.append(Paragraph("4. Explain to evaluators: <i>'We intentionally seeded 12 duplicates and 3 corrupt rows in Q1 data. Our cleaning engine caught all 12 duplicates and 3 rejected rows, resulting in an audited Quality Score of 85%.'</i>", styles["BodyTextCustom"]))
    story.append(Paragraph("5. Show the <b>Column Completeness</b> breakdown: each column shows its null percentage and data type.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Viva Questions & Answers
    story.append(Paragraph("Top 5 Viva / Interview Questions & Ready Answers", styles["SectionHeader"]))

    qas = [
        ("Q1: Why use cryptographic SHA-256 for deduplication?",
         "A1: SHA-256 gives a fixed 64-character deterministic fingerprint regardless of record size. By indexing this hash in our ingested_records table, duplicate checks run in O(1) time complexity rather than comparing every individual string column across millions of rows."),
        ("Q2: How do you handle schema differences between CSV and JSON files?",
         "A2: Our normalizer module parses both into canonical dictionary representations. It converts all column keys to snake_case, converts non-standard null representations ('N/A', 'null', '') to standard None, and validates types against our schema contract."),
        ("Q3: What happens to corrupt or rejected rows?",
         "A3: Corrupt rows are isolated and tracked in pipeline_runs.rows_rejected and the quality report. This allows clean records to proceed immediately to Member 3's warehouse without blocking the business."),
        ("Q4: Why use PySpark instead of standard Pandas for the ETL?",
         "A4: Pandas runs in-memory on a single CPU core. PySpark is designed for distributed computing across a cluster using resilient distributed datasets (RDDs) and DataFrames, allowing our pipeline to scale to gigabytes or terabytes of enterprise data."),
        ("Q5: How does your module connect with Member 3 (Warehouse)?",
         "A5: Once my pipeline validates and cleans the data, it writes clean Parquet files to the staged zone and populates the Postgres staging table. Member 3's SQL upsert jobs pick up from this staging table to load the Star Schema."),
    ]
    for q, a in qas:
        story.append(Paragraph(q, styles["QuestionText"]))
        story.append(Paragraph(a, styles["AnswerText"]))

    doc.build(story, canvasmaker=NumberedCanvas)


def build_pdf_member_3(output_path):
    styles = get_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44,
    )
    story = []

    # Title Banner
    story.append(Paragraph("MEMBER 3: DATA WAREHOUSE & ORCHESTRATION", styles["DocTitle"]))
    story.append(Paragraph("Role: Data Warehouse & Pipeline Orchestration Engineer | Project: DataFlow Analytics Platform", styles["DocSubTitle"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4F46E5"), spaceAfter=10))

    # In Simple Terms
    story.append(make_callout(
        "YOUR ROLE IN SIMPLE TERMS",
        "You are the <b>database architect and automation conductor</b>. Once data is cleaned by Member 2, it needs to be stored "
        "in an enterprise database structure called a <b>Star Schema</b> so business questions can be answered in milliseconds. "
        "You also manage <b>SCD Type 2</b> (tracking customer history when they change tiers or addresses). Finally, you configure "
        "<b>Apache Airflow DAGs</b> (automated timers and pipelines) so the entire data pipeline runs smoothly on schedule.",
        styles, bg_color="#EEF2FF", border_color="#C7D2FE", title_color="#4338CA"
    ))
    story.append(Spacer(1, 10))

    # Why It Matters
    story.append(make_callout(
        "WHY YOUR WORK MATTERS TO THE TEAM",
        "A regular database slows down when millions of rows are queried. Your Star Schema and Materialized Views allow Member 5's dashboard "
        "to load charts in under 50 milliseconds. Your Airflow DAGs turn manual scripts into an enterprise-grade automated pipeline with retries and logging.",
        styles, bg_color="#ECFDF5", border_color="#A7F3D0", title_color="#065F46"
    ))
    story.append(Spacer(1, 10))

    # Codebase Ownership
    story.append(Paragraph("Your Exact Files in the Repository", styles["SectionHeader"]))
    files_data = [
        [Paragraph("File Path", styles["BodyTextBold"]), Paragraph("What It Does & Why You Own It", styles["BodyTextBold"])],
        [
            Paragraph("backend/alembic/versions/", styles["CodePath"]),
            Paragraph("Database migration scripts: 0001 (metadata), 0002 (concurrent ingestion), 0003 (Star Schema & Materialized Views).", styles["BodyTextCustom"])
        ],
        [
            Paragraph("spark-jobs/dataflow_etl/warehouse.py", styles["CodePath"]),
            Paragraph("SQL logic performing idempotent upserts into fact_sales, fact_orders, dim_product, and SCD Type 2 dim_customer.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/services/warehouse.py", styles["CodePath"]),
            Paragraph("Warehouse explorer service allowing authorized users to inspect table schemas, record counts, and live samples.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("airflow/dags/dataset_ingestion_dag.py", styles["CodePath"]),
            Paragraph("Scheduled DAG (runs every 2 min) using dynamic task mapping to trigger PySpark ETL for all pending datasets.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("airflow/dags/reporting_refresh_dag.py", styles["CodePath"]),
            Paragraph("Hourly Airflow DAG refreshing PostgreSQL materialized reporting views.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("docker-compose.yml & docker/", styles["CodePath"]),
            Paragraph("Docker configuration defining Postgres 16, Airflow (scheduler/webserver), Redis, and MinIO.", styles["BodyTextCustom"])
        ],
    ]
    t_files = Table(files_data, colWidths=[210, letter[0] - 282])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_files)
    story.append(Spacer(1, 10))

    # Key Concepts
    story.append(Paragraph("Key Technical Concepts You Need to Know", styles["SectionHeader"]))
    story.append(Paragraph("<b>1. Star Schema Modeling:</b> Consists of centralized <b>Fact tables</b> containing numeric measurements (e.g., <code>fact_sales</code> with quantities and revenues) surrounded by <b>Dimension tables</b> containing descriptive context (e.g., <code>dim_product</code>, <code>dim_customer</code>, <code>dim_date</code>, <code>dim_region</code>).", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>2. SCD Type 2 (Slowly Changing Dimensions):</b> What happens if a customer changes their tier from 'Silver' to 'Gold'? In Type 1, you overwrite the record (losing past history). In <b>Type 2</b>, you close the old record with an expiration date and insert a new record with <code>is_current = True</code>. This preserves historical reporting accuracy.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>3. Materialized Views:</b> Regular views execute the full query every time. Materialized views pre-calculate and store the result on disk (e.g., <code>rpt_daily_revenue</code>), making dashboard revenue lookups instantaneous.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>4. Apache Airflow DAGs:</b> Directed Acyclic Graphs (DAGs) define workflow dependencies. Our ingestion DAG checks every 2 minutes for uploaded datasets and uses dynamic task mapping (<code>.expand()</code>) to spin up parallel worker tasks.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Step-by-Step Demo
    story.append(Paragraph("Step-by-Step: What to Show in Your Project Demo", styles["SectionHeader"]))
    story.append(Paragraph("1. In the web app, navigate to <b>Warehouse Explorer</b> in the left sidebar.", styles["BodyTextCustom"]))
    story.append(Paragraph("2. Show the list of Star Schema tables: point out <code>warehouse.fact_sales</code>, <code>fact_orders</code>, <code>dim_customer</code>, and reporting materialized views.", styles["BodyTextCustom"]))
    story.append(Paragraph("3. Click on <b>'dim_customer'</b> and show the table sample: highlight columns <code>effective_from</code>, <code>effective_to</code>, and <code>is_current</code> to demonstrate <b>SCD Type 2</b>.", styles["BodyTextCustom"]))
    story.append(Paragraph("4. Click on <b>'fact_sales'</b> to show line-item grain, and contrast it with <b>'fact_orders'</b> which is aggregated at order grain.", styles["BodyTextCustom"]))
    story.append(Paragraph("5. Explain the Airflow orchestrator: show the DAG files in <code>airflow/dags/</code> and explain how the scheduler handles automated retries on failure.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Viva Questions & Answers
    story.append(Paragraph("Top 5 Viva / Interview Questions & Ready Answers", styles["SectionHeader"]))

    qas = [
        ("Q1: What is the difference between Fact tables and Dimension tables?",
         "A1: Fact tables hold numeric facts and foreign keys at a specific grain (e.g., order revenue, quantity sold). Dimension tables store descriptive context attributes (customer name, product category, region) used to filter, group, and slice facts in business reports."),
        ("Q2: Why did you implement two fact tables (fact_sales and fact_orders)?",
         "A2: They serve different grains. fact_sales is at the line-item grain (one row per product in an order), which is necessary for product analysis. fact_orders is aggregated at the order level, which is optimal for analyzing shipping costs, order sizes, and customer purchasing frequency."),
        ("Q3: What is SCD Type 2 and why is it superior to Type 1?",
         "A3: SCD Type 1 overwrites old values, which erases history and corrupts past reports. SCD Type 2 preserves historical changes by versioning dimension rows with effective date timestamps and an is_current flag, enabling point-in-time historical reporting."),
        ("Q4: What is an Alembic migration and why not create tables directly in SQL?",
         "A4: Alembic allows version-controlled, repeatable database schema evolutions. If team members pull new code, running alembic upgrade head automatically updates their database schema in sync with the ORM models without data loss."),
        ("Q5: How does your module connect with Member 4 (ML & Backend)?",
         "A5: Member 4's ML service queries my star schema tables (dim_date and fact_sales) to pull aggregated daily revenue time-series data for anomaly detection and forecasting algorithms."),
    ]
    for q, a in qas:
        story.append(Paragraph(q, styles["QuestionText"]))
        story.append(Paragraph(a, styles["AnswerText"]))

    doc.build(story, canvasmaker=NumberedCanvas)


def build_pdf_member_4(output_path):
    styles = get_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44,
    )
    story = []

    # Title Banner
    story.append(Paragraph("MEMBER 4: MACHINE LEARNING & BACKEND APIS", styles["DocTitle"]))
    story.append(Paragraph("Role: ML Insights & Core REST API Backend Engineer | Project: DataFlow Analytics Platform", styles["DocSubTitle"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4F46E5"), spaceAfter=10))

    # In Simple Terms
    story.append(make_callout(
        "YOUR ROLE IN SIMPLE TERMS",
        "You are the <b>data scientist and API backend engineer</b>. Storing data is good, but businesses want actionable intelligence. "
        "Your job is to run smart mathematical and ML algorithms over the data to detect unusual <b>anomalies</b> (like fraud or spikes), "
        "<b>forecast</b> future sales trends, calculate <b>correlations</b> between columns, detect <b>data drift</b> between uploads, "
        "and expose all these insights through secure, fast <b>FastAPI REST endpoints</b> protected by JWT security.",
        styles, bg_color="#EEF2FF", border_color="#C7D2FE", title_color="#4338CA"
    ))
    story.append(Spacer(1, 10))

    # Why It Matters
    story.append(make_callout(
        "WHY YOUR WORK MATTERS TO THE TEAM",
        "You transform raw stored numbers into actionable business intelligence. Without your statistical models, the platform would just be "
        "a dumb database. With your algorithms, the platform can warn managers: <i>'Warning: sales dropped abnormally on Tuesday'</i> or "
        "<i>'Notice: revenue is shifting away from Electronics to Apparel'</i>.",
        styles, bg_color="#ECFDF5", border_color="#A7F3D0", title_color="#065F46"
    ))
    story.append(Spacer(1, 10))

    # Codebase Ownership
    story.append(Paragraph("Your Exact Files in the Repository", styles["SectionHeader"]))
    files_data = [
        [Paragraph("File Path", styles["BodyTextBold"]), Paragraph("What It Does & Why You Own It", styles["BodyTextBold"])],
        [
            Paragraph("backend/app/services/insights.py", styles["CodePath"]),
            Paragraph("Core ML engine: anomaly detection (Z-score + IQR), linear trend forecasting, Pearson correlation matrix, and data drift.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/services/profiling.py", styles["CodePath"]),
            Paragraph("Computes column distribution statistics, numeric histograms, categorical frequencies, and auto-generated natural language summaries.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/services/ml.py", styles["CodePath"]),
            Paragraph("Warehouse-level statistical models: Holt-Winters exponential smoothing and daily revenue anomaly detection.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/api/v1/dataset_insights.py & ml.py", styles["CodePath"]),
            Paragraph("FastAPI routers exposing /profile, /statistics, /ml-insights, /anomalies, and /forecast endpoints.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/app/core/security.py & auth.py", styles["CodePath"]),
            Paragraph("Implements JWT token creation, password hashing with bcrypt, and role-based access control (Admin vs. Analyst).", styles["BodyTextCustom"])
        ],
        [
            Paragraph("backend/tests/test_insights.py & test_ml.py", styles["CodePath"]),
            Paragraph("Unit tests verifying mathematical accuracy of Z-scores, correlation bounds [-1, 1], and forecast outputs.", styles["BodyTextCustom"])
        ],
    ]
    t_files = Table(files_data, colWidths=[210, letter[0] - 282])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_files)
    story.append(Spacer(1, 10))

    # Key Concepts
    story.append(Paragraph("Key Technical Concepts You Need to Know", styles["SectionHeader"]))
    story.append(Paragraph("<b>1. Anomaly Detection (Z-Score & IQR):</b> A Z-score measures how many standard deviations a value is from the mean (|Z| > 3 indicates an outlier). Interquartile Range (IQR) fences catch skew-resistant outliers: values outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]. Using both guarantees explainable outlier detection.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>2. Time-Series Forecasting:</b> Uses moving averages combined with linear slope trend modeling to forecast revenue over a 14-to-60 day horizon with confidence intervals.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>3. Pearson Correlation Matrix:</b> Computes correlation coefficients between all numeric columns. Values close to +1 indicate strong positive relationship, -1 indicates strong inverse relationship, and near 0 indicates independence.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>4. Data Drift Detection:</b> Compares the two most recent ingestions of a dataset to measure schema changes, dtype changes, row-count shifts, and null-ratio drift.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>5. JWT Authentication & RBAC:</b> JSON Web Tokens provide stateless security. User roles (Admin vs Analyst) are enforced through FastAPI dependency guards (<code>require_admin</code>).", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Step-by-Step Demo
    story.append(Paragraph("Step-by-Step: What to Show in Your Project Demo", styles["SectionHeader"]))
    story.append(Paragraph("1. In the web app, navigate to <b>Dataset Catalog</b> and click on <b>'Sales Q1 2026'</b>.", styles["BodyTextCustom"]))
    story.append(Paragraph("2. Show the <b>ML Insights tab</b>: highlight the auto-generated natural language summary explaining dataset distribution.", styles["BodyTextCustom"]))
    story.append(Paragraph("3. Show the <b>Anomaly Detection</b> panel: point out the detected outliers in quantity and order volume.", styles["BodyTextCustom"]))
    story.append(Paragraph("4. Show the <b>Forecasting chart</b>: demonstrate how the 14-day projection line extends into the future based on past daily moving averages.", styles["BodyTextCustom"]))
    story.append(Paragraph("5. Show the <b>Correlation Matrix</b> heatmap: point out strong feature pairings (e.g., unit_price vs total_amount).", styles["BodyTextCustom"]))
    story.append(Paragraph("6. Show the <b>OpenAPI Docs (http://localhost:8000/docs)</b>: execute a live query on <code>/api/v1/datasets/{id}/ml-insights</code>.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Viva Questions & Answers
    story.append(Paragraph("Top 5 Viva / Interview Questions & Ready Answers", styles["SectionHeader"]))

    qas = [
        ("Q1: Why choose explainable statistical methods over complex deep learning?",
         "A1: In enterprise analytics, business stakeholders need to know WHY an alert was triggered. Z-scores and IQR fences provide clear, defensible mathematical thresholds that are fast to compute, run in real time without high GPU costs, and don't hallucinate."),
        ("Q2: How does your dataset drift detection work?",
         "A2: We compare the latest ingestion with the preceding run across four dimensions: schema alterations, column data-type changes, null-ratio divergence, and row-count volatility. If drift exceeds threshold, we generate actionable recommendations."),
        ("Q3: How does JWT authentication protect the endpoints?",
         "A3: When a user logs in with valid credentials, we issue a cryptographically signed JWT token with an expiration time. Every API request includes this token in the Authorization Bearer header, which FastAPI validates statelessly using HMAC-SHA256."),
        ("Q4: What is the purpose of in-memory DataFrame caching in your service?",
         "A4: Parsing raw Parquet or CSV files on every page click would cause disk I/O bottlenecks. We cache the parsed pandas DataFrame in an LRU (Least Recently Used) cache keyed by (dataset_id, updated_at) for instant sub-10ms response times."),
        ("Q5: How does your module connect with Member 5 (Frontend)?",
         "A5: My REST endpoints provide typed JSON responses (/ml-insights, /anomalies, /forecast) consumed directly by Member 5's React TanStack Query hooks to render live Recharts graphs."),
    ]
    for q, a in qas:
        story.append(Paragraph(q, styles["QuestionText"]))
        story.append(Paragraph(a, styles["AnswerText"]))

    doc.build(story, canvasmaker=NumberedCanvas)


def build_pdf_member_5(output_path):
    styles = get_styles()
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=44,
        bottomMargin=44,
    )
    story = []

    # Title Banner
    story.append(Paragraph("MEMBER 5: FRONTEND UI & REAL-TIME MONITORING", styles["DocTitle"]))
    story.append(Paragraph("Role: Frontend UI/UX & Real-Time Monitoring Engineer | Project: DataFlow Analytics Platform", styles["DocSubTitle"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#4F46E5"), spaceAfter=10))

    # In Simple Terms
    story.append(make_callout(
        "YOUR ROLE IN SIMPLE TERMS",
        "You are the <b>visual architect and user experience engineer</b>. You build the 12-page web application that clients, "
        "managers, and evaluators actually see and touch. You connect to all the backend APIs written by your teammates, translate raw numbers "
        "into gorgeous <b>interactive charts and KPI cards</b>, build an interactive <b>Data Lineage diagram</b>, and implement "
        "<b>real-time polling</b> so the screen updates live without refreshing the browser.",
        styles, bg_color="#EEF2FF", border_color="#C7D2FE", title_color="#4338CA"
    ))
    story.append(Spacer(1, 10))

    # Why It Matters
    story.append(make_callout(
        "WHY YOUR WORK MATTERS TO THE TEAM",
        "A project can have the most advanced backend, but if the user interface is ugly, slow, or confusing, people think the project is broken. "
        "Your frontend is the showcase of the entire team's hard work, demonstrating every stage from ingestion to ML insights.",
        styles, bg_color="#ECFDF5", border_color="#A7F3D0", title_color="#065F46"
    ))
    story.append(Spacer(1, 10))

    # Codebase Ownership
    story.append(Paragraph("Your Exact Files in the Repository", styles["SectionHeader"]))
    files_data = [
        [Paragraph("File Path", styles["BodyTextBold"]), Paragraph("What It Does & Why You Own It", styles["BodyTextBold"])],
        [
            Paragraph("frontend/src/pages/DashboardPage.tsx", styles["CodePath"]),
            Paragraph("Executive overview dashboard: live ingestion metrics, sequential vs. concurrent timing charts, and failure toggles.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("frontend/src/pages/DatasetsPage.tsx & DatasetDetailPage.tsx", styles["CodePath"]),
            Paragraph("Dataset catalog and comprehensive 7-tab deep-dive views (Overview, Stats, ML Insights, Quality, Schema, Preview, Lineage).", styles["BodyTextCustom"])
        ],
        [
            Paragraph("frontend/src/components/LineageView.tsx & LineagePage.tsx", styles["CodePath"]),
            Paragraph("Interactive DAG Lineage visualizer displaying the end-to-end path from raw S3 file to Spark to Warehouse.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("frontend/src/pages/WarehousePage.tsx & DataQualityPage.tsx", styles["CodePath"]),
            Paragraph("Warehouse Explorer table browser and platform-wide data quality scoring dashboard.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("frontend/src/lib/api.ts & auth.tsx", styles["CodePath"]),
            Paragraph("Typed REST client, JWT token storage, automatic 401 redirect handling, and React authentication context.", styles["BodyTextCustom"])
        ],
        [
            Paragraph("frontend/src/components/ui.tsx & Layout.tsx", styles["CodePath"]),
            Paragraph("Design system: Card, StatusBadge, formatBytes, PageHeader, Sidebar navigation, and responsive navbar.", styles["BodyTextCustom"])
        ],
    ]
    t_files = Table(files_data, colWidths=[210, letter[0] - 282])
    t_files.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t_files)
    story.append(Spacer(1, 10))

    # Key Concepts
    story.append(Paragraph("Key Technical Concepts You Need to Know", styles["SectionHeader"]))
    story.append(Paragraph("<b>1. React 18 & TypeScript:</b> Uses modern functional components, hooks (<code>useState</code>, <code>useMemo</code>), and strict TypeScript types (defined in <code>types.ts</code>) ensuring compile-time safety across all API payloads.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>2. TanStack React Query:</b> Manages asynchronous server state. Features automatic background polling (every 4 seconds for concurrent runs, 15 seconds for dashboard KPIs), automatic query invalidation, and data caching.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>3. Recharts Visualizations:</b> Responsive SVG data charts including bar charts (daily runs, category revenue), line charts (forecasts, revenue over time), and status gauges.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>4. Interactive Data Lineage Graph:</b> Custom component displaying node-and-edge directed graphs showing the exact journey of a dataset from Raw S3 -> PySpark -> Postgres Staging -> Star Schema.", styles["BodyTextCustom"]))
    story.append(Paragraph("<b>5. Failure Simulation & Live State:</b> Built an interactive toggle allowing evaluators to simulate an API breakdown and watch the UI transition smoothly to <i>PARTIAL_SUCCESS</i>.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Step-by-Step Demo
    story.append(Paragraph("Step-by-Step: What to Show in Your Project Demo", styles["SectionHeader"]))
    story.append(Paragraph("1. Open <b>http://localhost:5173</b> and sign in using the login screen.", styles["BodyTextCustom"]))
    story.append(Paragraph("2. Walk evaluators through the <b>Sidebar navigation</b>: 12 complete pages designed with clean Tailwind CSS styling.", styles["BodyTextCustom"]))
    story.append(Paragraph("3. On the Dashboard, point to the <b>live polling animation</b> on the Concurrent Ingestion panel.", styles["BodyTextCustom"]))
    story.append(Paragraph("4. Navigate to <b>Datasets</b> -> open <b>'Sales Q1 2026'</b> -> smoothly switch between the <b>7 tabs</b>: Overview, Statistics, ML Insights, Quality, Schema, Preview, and Lineage.", styles["BodyTextCustom"]))
    story.append(Paragraph("5. On the <b>Lineage tab</b>, show the visual graph tracing the data flow from raw storage to warehouse fact tables.", styles["BodyTextCustom"]))
    story.append(Paragraph("6. Show responsive behavior: demonstrate how cards and charts adapt cleanly to different screen sizes.", styles["BodyTextCustom"]))
    story.append(Spacer(1, 10))

    # Viva Questions & Answers
    story.append(Paragraph("Top 5 Viva / Interview Questions & Ready Answers", styles["SectionHeader"]))

    qas = [
        ("Q1: Why use TanStack Query instead of simple useEffect and fetch?",
         "A1: Standard useEffect requires manual handling of loading states, error states, cancellation, caching, and polling timers. TanStack Query provides battle-tested server-state management with automatic background refetching, deduplication of identical requests, and smart cache invalidation."),
        ("Q2: How does your UI update live during concurrent ingestion?",
         "A2: We configure a refetchInterval of 4,000 ms on the concurrentRuns query. When the user clicks 'Run All Sources', the status switches to 'running' and updates automatically to 'completed' as soon as the backend finishes, without needing a full page reload."),
        ("Q3: How does your client-side auth guard protect private routes?",
         "A3: In auth.tsx and App.tsx, we wrap routes in a ProtectedRoute component. It checks for a valid JWT token in localStorage. If absent or expired, it redirects the user to /login; if the user's role is not authorized for an admin route, it displays an access denied state."),
        ("Q4: How did you optimize bundle size and rendering performance?",
         "A4: We use Vite for lightning-fast HMR and code splitting. Recharts components are wrapped in ResponsiveContainer with memoized data calculations so chart re-renders occur only when underlying metrics change."),
        ("Q5: How does your frontend tie together the work of all 4 teammates?",
         "A5: My UI surfaces Member 1's ingestion throughput and health, Member 2's quality scores and duplicate metrics, Member 3's warehouse star schema tables, and Member 4's ML anomaly detection charts in one unified experience."),
    ]
    for q, a in qas:
        story.append(Paragraph(q, styles["QuestionText"]))
        story.append(Paragraph(a, styles["AnswerText"]))

    doc.build(story, canvasmaker=NumberedCanvas)


def main():
    desktop_dir = Path(r"C:\Users\KIIT0001\OneDrive\Desktop\Team_Member_Role_Guides")
    desktop_dir.mkdir(parents=True, exist_ok=True)

    repo_docs_dir = Path(__file__).resolve().parent.parent / "docs" / "team_roles"
    repo_docs_dir.mkdir(parents=True, exist_ok=True)

    members = [
        ("Member_1_Ingestion_and_Storage_Engineer.pdf", build_pdf_member_1),
        ("Member_2_ETL_and_Data_Quality_Engineer.pdf", build_pdf_member_2),
        ("Member_3_Data_Warehouse_and_Orchestration_Engineer.pdf", build_pdf_member_3),
        ("Member_4_ML_Insights_and_Backend_API_Engineer.pdf", build_pdf_member_4),
        ("Member_5_Frontend_UI_and_Monitoring_Engineer.pdf", build_pdf_member_5),
    ]

    print("Generating 5 individual PDF role guides...")
    for filename, build_fn in members:
        desktop_file = desktop_dir / filename
        repo_file = repo_docs_dir / filename

        build_fn(desktop_file)
        # Also copy to repo docs
        repo_file.write_bytes(desktop_file.read_bytes())
        print(f"Generated: {desktop_file.name} ({desktop_file.stat().st_size // 1024} KB)")

    print("\nAll 5 PDFs generated successfully!")


if __name__ == "__main__":
    main()
