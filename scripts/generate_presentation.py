"""Script to generate a professional, modern 16-slide PowerPoint presentation
for the DataFlow Analytics Platform.
"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# -----------------------------------------------------------------------------
# Color Palette Constants
# -----------------------------------------------------------------------------
NAVY_DARK    = RGBColor(15, 23, 42)      # #0F172A - Dominant background for title / accent
NAVY_LIGHT   = RGBColor(30, 41, 59)      # #1E293B - Card backgrounds in dark theme
INDIGO       = RGBColor(79, 70, 229)     # #4F46E5 - Brand primary
BLUE_ACCENT  = RGBColor(37, 99, 235)     # #2563EB - Highlights
EMERALD      = RGBColor(16, 185, 129)    # #10B981 - Success / metrics
SLATE_GRAY   = RGBColor(100, 116, 139)   # #64748B - Subtitles / borders
CARD_BG      = RGBColor(248, 250, 252)   # #F8FAFC - Content card background
CARD_BORDER  = RGBColor(226, 232, 240)   # #E2E8F0 - Content card borders
WHITE        = RGBColor(255, 255, 255)
DARK_TEXT    = RGBColor(15, 23, 42)
MUTED_TEXT   = RGBColor(71, 85, 105)


def create_deck():
    prs = Presentation()
    # Set 16:9 widescreen dimensions (13.333 x 7.5 inches)
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Helper: add header to content slide
    def add_slide_header(slide, category_pill, title_text, subtitle_text):
        # Category pill
        pill = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(2.2), Inches(0.32)
        )
        pill.fill.solid()
        pill.fill.fore_color.rgb = RGBColor(238, 242, 255)  # Indigo-50
        pill.line.color.rgb = RGBColor(199, 210, 254)      # Indigo-200
        pill.line.width = Pt(1)
        tf = pill.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = category_pill.upper()
        p.font.name = "Arial"
        p.font.size = Pt(9)
        p.font.bold = True
        p.font.color.rgb = INDIGO
        p.alignment = PP_ALIGN.CENTER

        # Title
        t_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.55))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title_text
        p_t.font.name = "Arial"
        p_t.font.size = Pt(20)
        p_t.font.bold = True
        p_t.font.color.rgb = DARK_TEXT

        # Subtitle
        s_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.7), Inches(0.35))
        tf_s = s_box.text_frame
        tf_s.word_wrap = True
        tf_s.margin_left = tf_s.margin_top = tf_s.margin_right = tf_s.margin_bottom = 0
        p_s = tf_s.paragraphs[0]
        p_s.text = subtitle_text
        p_s.font.name = "Arial"
        p_s.font.size = Pt(11)
        p_s.font.color.rgb = MUTED_TEXT

        # Thin rule under header
        rule = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.7), Inches(11.733), Inches(0.02)
        )
        rule.fill.solid()
        rule.fill.fore_color.rgb = CARD_BORDER
        rule.line.fill.background()

    # Helper: add footer to content slide
    def add_slide_footer(slide, slide_num):
        footer = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(11.733), Inches(0.3))
        tf = footer.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = "DataFlow Analytics Platform — Academic Capstone Project  |  Faculty Guide: Dr. Jagannath Singh"
        p.font.name = "Arial"
        p.font.size = Pt(8.5)
        p.font.color.rgb = SLATE_GRAY

        # Slide Number on right
        num_box = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.0), Inches(0.3))
        tf_n = num_box.text_frame
        p_n = tf_n.paragraphs[0]
        p_n.text = f"{slide_num} / 16"
        p_n.font.name = "Arial"
        p_n.font.size = Pt(8.5)
        p_n.font.bold = True
        p_n.font.color.rgb = SLATE_GRAY
        p_n.alignment = PP_ALIGN.RIGHT

    # Helper: create card shape
    def add_card(slide, left, top, width, height, title, items, badge="", accent_color=INDIGO):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1)

        # Accent top border
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent_color
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), height - Inches(0.25))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        # Title
        p_head = tf.paragraphs[0]
        p_head.text = title
        p_head.font.name = "Arial"
        p_head.font.size = Pt(13)
        p_head.font.bold = True
        p_head.font.color.rgb = DARK_TEXT
        p_head.space_after = Pt(8)

        # Bullet items
        for item in items:
            p = tf.add_paragraph()
            p.text = f"• {item}"
            p.font.name = "Arial"
            p.font.size = Pt(9.5)
            p.font.color.rgb = MUTED_TEXT
            p.space_after = Pt(4)

    # -------------------------------------------------------------------------
    # SLIDE 1: Title & Team Introduction
    # -------------------------------------------------------------------------
    slide1 = prs.slides.add_slide(blank_layout)
    bg1 = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = NAVY_DARK
    bg1.line.fill.background()

    # Title & Subtitle on left
    tbox = slide1.shapes.add_textbox(Inches(0.8), Inches(1.2), Inches(6.8), Inches(4.5))
    tf = tbox.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "DATA ENGINEERING & ANALYTICS"
    p0.font.name = "Arial"
    p0.font.size = Pt(11)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(129, 140, 248) # Indigo-400
    p0.space_after = Pt(12)

    p1 = tf.add_paragraph()
    p1.text = "DataFlow Analytics Platform"
    p1.font.name = "Arial"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_after = Pt(10)

    p2 = tf.add_paragraph()
    p2.text = "Enterprise-Grade Concurrent Ingestion, PySpark ETL, Star Schema Data Warehousing & Explainable Machine Learning Dashboard."
    p2.font.name = "Arial"
    p2.font.size = Pt(13)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.space_after = Pt(28)

    p3 = tf.add_paragraph()
    p3.text = "GUIDED BY:"
    p3.font.name = "Arial"
    p3.font.size = Pt(10)
    p3.font.bold = True
    p3.font.color.rgb = RGBColor(148, 163, 184)
    p3.space_after = Pt(4)

    p4 = tf.add_paragraph()
    p4.text = "Dr. Jagannath Singh"
    p4.font.name = "Arial"
    p4.font.size = Pt(16)
    p4.font.bold = True
    p4.font.color.rgb = EMERALD

    # Team Card on Right (Roll Number Order)
    rcard = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.0), Inches(1.0), Inches(4.5), Inches(5.5))
    rcard.fill.solid()
    rcard.fill.fore_color.rgb = NAVY_LIGHT
    rcard.line.color.rgb = RGBColor(51, 65, 85)
    rcard.line.width = Pt(1)

    # Accent line on card
    cbar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.0), Inches(1.0), Inches(4.5), Inches(0.08))
    cbar.fill.solid()
    cbar.fill.fore_color.rgb = INDIGO
    cbar.line.fill.background()

    rtbox = slide1.shapes.add_textbox(Inches(8.3), Inches(1.3), Inches(3.9), Inches(5.0))
    rtf = rtbox.text_frame
    rtf.word_wrap = True

    rp0 = rtf.paragraphs[0]
    rp0.text = "PROJECT TEAM (ROLL NUMBER ORDER)"
    rp0.font.name = "Arial"
    rp0.font.size = Pt(11)
    rp0.font.bold = True
    rp0.font.color.rgb = RGBColor(129, 140, 248)
    rp0.space_after = Pt(16)

    team_members = [
        ("1. Saurav Prakash", "Roll No: 2305240", "Frontend UI/UX & Real-Time Monitoring"),
        ("2. Saptak Mandal", "Roll No: 2305730", "Data Ingestion & Cloud Storage (asyncio)"),
        ("3. Saurav Raj", "Roll No: 2305734", "ETL Pipeline & Data Quality Framework"),
        ("4. Sarondip Biswas", "Roll No: 2306137", "Data Warehouse & Airflow Orchestration"),
        ("5. Hussain Patel", "Roll No: 23053437", "Machine Learning Insights & REST APIs"),
    ]

    for name, roll, role in team_members:
        p_name = rtf.add_paragraph()
        p_name.text = name
        p_name.font.name = "Arial"
        p_name.font.size = Pt(12)
        p_name.font.bold = True
        p_name.font.color.rgb = WHITE

        p_info = rtf.add_paragraph()
        p_info.text = f"{roll}  |  {role}"
        p_info.font.name = "Arial"
        p_info.font.size = Pt(9)
        p_info.font.color.rgb = RGBColor(148, 163, 184)
        p_info.space_after = Pt(8)

    # -------------------------------------------------------------------------
    # SLIDE 2: Problem Statement & Motivation
    # -------------------------------------------------------------------------
    slide2 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide2, "Context & Challenges", "The Enterprise Data Engineering Problem Statement", "Modern organizations struggle with slow, corrupt, and unmonitored data ingestion pipelines.")
    add_slide_footer(slide2, 2)

    add_card(slide2, Inches(0.8), Inches(1.9), Inches(3.6), Inches(4.9), "1. Network Latency & Bottlenecks", [
        "Sequential API calls compound external network latency (400ms + 600ms + 300ms = 1,300ms+).",
        "Single-threaded I/O blocks CPU execution while waiting for network responses.",
        "External timeouts or intermittent HTTP 500 errors often crash entire batch jobs.",
        "Lack of granular per-source latency and health tracking creates operational blindspots.",
    ], accent_color=RGBColor(239, 68, 68))

    add_card(slide2, Inches(4.8), Inches(1.9), Inches(3.6), Inches(4.9), "2. Data Corruption & Silent Failures", [
        "'Garbage in, garbage out': upstream suppliers emit duplicates, negative quantities, and unparseable dates.",
        "Traditional database composite unique constraints fail when payload structures drift.",
        "Corrupt records crash standard ETL scripts, causing complete pipeline halts.",
        "Absence of quantifiable data quality scoring leaves business analysts distrustful.",
    ], accent_color=RGBColor(245, 158, 11))

    add_card(slide2, Inches(8.8), Inches(1.9), Inches(3.6), Inches(4.9), "3. Slow Analytics & Black-Box ML", [
        "Raw transactional tables cause slow OLAP aggregation queries across millions of rows.",
        "Overwriting customer profiles (SCD Type 1) permanently destroys historical reporting truth.",
        "Black-box machine learning models fail to explain why an anomaly alert was triggered.",
        "Disjointed toolsets: engineering, warehousing, and frontend UI remain in separate silos.",
    ], accent_color=INDIGO)

    # -------------------------------------------------------------------------
    # SLIDE 3: Overall Architecture & Medallion Data Flow
    # -------------------------------------------------------------------------
    slide3 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide3, "System Architecture", "End-to-End Medallion Data Engineering Architecture", "A unified journey from raw multi-source ingestion to curated star schema analytics.")
    add_slide_footer(slide3, 3)

    add_card(slide3, Inches(0.8), Inches(1.9), Inches(2.7), Inches(4.9), "Bronze (Raw Zone)", [
        "Simulated mock external APIs (Sales Orders, Payments, Web Analytics).",
        "CSV, JSON, and XLSX direct file uploads from analysts.",
        "Stored in immutable object storage (AWS S3 or MinIO) under timestamped paths.",
        "Preserves untouched source truth for auditability and pipeline replayability.",
    ], accent_color=RGBColor(180, 83, 9))

    add_card(slide3, Inches(3.8), Inches(1.9), Inches(2.7), Inches(4.9), "Silver (Staged Zone)", [
        "Distributed PySpark transformations (casting, trimming, snake_casing).",
        "SHA-256 cryptographic record deduplication.",
        "Rejection accounting isolating corrupt rows without pipeline crash.",
        "Curated columnar Parquet files written to staged bucket & staging SQL tables.",
    ], accent_color=SLATE_GRAY)

    add_card(slide3, Inches(6.8), Inches(1.9), Inches(2.7), Inches(4.9), "Gold (Warehouse)", [
        "PostgreSQL 16 Star Schema with surrogate keys.",
        "Line grain (fact_sales) & Order grain (fact_orders).",
        "dim_customer with SCD Type 2 tracking complete customer history.",
        "Pre-aggregated Materialized Views for sub-10ms query execution.",
    ], accent_color=RGBColor(217, 119, 6))

    add_card(slide3, Inches(9.8), Inches(1.9), Inches(2.7), Inches(4.9), "Analytics & UI Layer", [
        "FastAPI async REST endpoints with JWT authentication and RBAC.",
        "Explainable ML: Z-score & IQR anomaly detection, Holt-Winters forecast.",
        "React 18 + TypeScript + Tailwind CSS 12-page responsive dashboard.",
        "Live 4s auto-polling with TanStack Query and interactive SVG Lineage.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 4: Team Contribution & Work Breakdown Matrix
    # -------------------------------------------------------------------------
    slide4 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide4, "Team Collaboration", "Team Work Breakdown & Module Ownership Matrix", "Equal, specialized division of responsibilities across all 5 members.")
    add_slide_footer(slide4, 4)

    # Table of 5 members
    t_shape = slide4.shapes.add_table(6, 4, Inches(0.8), Inches(1.9), Inches(11.733), Inches(4.8))
    table = t_shape.table
    table.columns[0].width = Inches(2.5)
    table.columns[1].width = Inches(3.2)
    table.columns[2].width = Inches(2.6)
    table.columns[3].width = Inches(3.433)

    headers = ["Team Member (Roll No)", "Specialized Role & Domain", "Primary Tech Stack", "Core Deliverable & Ownership"]
    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY_DARK
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Arial"
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = WHITE

    rows_data = [
        ("Saurav Prakash\n(2305240)", "Frontend UI/UX & Real-Time Monitoring", "React 18, TypeScript, Tailwind, Recharts, TanStack Query", "12-page SaaS UI, 4s live polling, interactive SVG Lineage DAG, failure simulation toggle."),
        ("Saptak Mandal\n(2305730)", "Data Ingestion & Storage Infrastructure", "Python asyncio, AWS S3, MinIO, Boto3, Circuit Breakers", "Parallel API orchestrator, ~50% faster wall-clock proof, unified storage adapter, source health."),
        ("Saurav Raj\n(2305734)", "ETL Pipeline & Data Quality Framework", "PySpark 3.5, Parquet, SHA-256 Hashing, Python Regex", "Normalizer, deterministic cryptographic deduplicator, 0-100 quality scoring, reject accounting."),
        ("Sarondip Biswas\n(2306137)", "Data Warehousing & Airflow Orchestration", "PostgreSQL 16, Airflow 2.9, Alembic, Docker Compose", "Star Schema (fact_sales/orders), dim_customer SCD Type 2, 3 Airflow DAGs, Materialized Views."),
        ("Hussain Patel\n(23053437)", "Machine Learning Insights & Core REST APIs", "FastAPI, Pandas, Statsmodels, NumPy, JWT, Pydantic", "Z-Score/IQR anomaly engine, Holt-Winters & trend forecast, Pearson correlation, data drift API."),
    ]

    for row_idx, r in enumerate(rows_data, start=1):
        bg_col = CARD_BG if row_idx % 2 == 1 else WHITE
        for col_idx, text in enumerate(r):
            cell = table.cell(row_idx, col_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_col
            p = cell.text_frame.paragraphs[0]
            p.text = text
            p.font.name = "Arial"
            p.font.size = Pt(9)
            p.font.color.rgb = DARK_TEXT

    # -------------------------------------------------------------------------
    # SLIDE 5: Module 1 - Concurrent Asynchronous Ingestion (Saptak Mandal)
    # -------------------------------------------------------------------------
    slide5 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide5, "Member 1 · Saptak Mandal (2305730)", "Concurrent Ingestion Pipeline via Python asyncio", "Eliminating network latency bottlenecks through parallel coroutine scheduling.")
    add_slide_footer(slide5, 5)

    add_card(slide5, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Code & Concurrency Architecture", [
        "Core File: backend/app/ingestion/orchestrator.py",
        "Coroutines created for Sales Orders API, Payments Provider API, and Web Analytics.",
        "Code Pattern: asyncio.gather(*tasks, return_exceptions=True).",
        "Single-threaded event loop manages cooperative non-blocking network calls.",
        "return_exceptions=True prevents cascade failure when one provider is down.",
        "Individual network latencies (400ms, 600ms, 300ms) executed in parallel.",
    ], accent_color=INDIGO)

    add_card(slide5, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Empirical Proof of Concurrency", [
        "Sequential Sum Benchmark: ~1,300 ms.",
        "Actual Concurrent Wall-Clock: ~680 ms (~48% to 50% performance improvement).",
        "Mathematical Overlap Proof: Latest task's started_at is strictly before earliest completed_at.",
        "Automated pytest suite: test_measurable_concurrent_execution verifies overlap.",
        "Demonstrated live on UI with real-time overlapping visual execution bars.",
        "Zero memory overhead compared to heavy multi-threading or multi-processing.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 6: Module 1 - Storage & Health Monitoring (Saptak Mandal)
    # -------------------------------------------------------------------------
    slide6 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide6, "Member 1 · Saptak Mandal (2305730)", "Cloud Object Storage Abstraction & Source Health", "Pluggable S3/MinIO/Local architecture and fault-tolerant circuit tracking.")
    add_slide_footer(slide6, 6)

    add_card(slide6, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Pluggable Storage Abstraction (storage.py)", [
        "Implemented Strategy Design Pattern using Python Protocol (StorageBackend).",
        "AWS S3 Integration: boto3.client('s3') with AWS standard credential chain.",
        "Local MinIO: Local S3-compatible container development with 0 AWS costs.",
        "Local Storage Fallback: Direct filesystem persistence in data/local_storage/.",
        "Swappable via environment variable: STORAGE_BACKEND=s3 | minio | local.",
        "Zero code changes required between local testing and AWS production.",
    ], accent_color=BLUE_ACCENT)

    add_card(slide6, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Circuit-Breaker Source Health (health.py)", [
        "Real-time health monitoring of external data partners.",
        "Tracks: response_time_ms, consecutive_failures, last_success_at, last_failure_at.",
        "State Machine Transitions: healthy -> degraded -> failed -> unknown.",
        "Partial Failure Handling: When Payments API fails, run finishes as PARTIAL_SUCCESS.",
        "Sales and Web data are persisted safely; Payments API failure is isolated and alerted.",
        "Prevents downstream pipeline crashes during third-party service outages.",
    ], accent_color=RGBColor(245, 158, 11))

    # -------------------------------------------------------------------------
    # SLIDE 7: Module 2 - Data Normalization (Saurav Raj)
    # -------------------------------------------------------------------------
    slide7 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide7, "Member 2 · Saurav Raj (2305734)", "Data Normalization & Canonical Schema Engine", "Sanitizing heterogeneous external data formats into standard internal contracts.")
    add_slide_footer(slide7, 7)

    add_card(slide7, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Normalizer Mechanics (normalizer.py)", [
        "Core File: backend/app/ingestion/normalizer.py",
        "Column Header Standardization: Regex transforms 'Order Date', 'order-date', 'ORDER_DATE' into canonical snake_case.",
        "String Cleansing: Strips leading/trailing whitespace and converts empty strings, 'N/A', 'nan', 'null' to Python None / SQL NULL.",
        "Timestamp Standardization: Parses multi-format date strings into ISO-8601 UTC (YYYY-MM-DDTHH:MM:SSZ).",
        "Canonical Mapping: Wraps normalized records with source_id, record_id, and metadata.",
    ], accent_color=INDIGO)

    add_card(slide7, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Schema Contracts & Rejection Accounting", [
        "Schema Contracts enforce mandatory columns, data types, and value constraints.",
        "Graceful Pipeline Degradation: Corrupt records do NOT crash the ETL pipeline.",
        "Corrupt dates (e.g. '2099-99-99') or negative quantities are counted as rejected.",
        "rows_rejected counter tracks data errors per batch for auditor review.",
        "Valid records proceed immediately to staging, ensuring business continuity.",
        "Unit tested in test_data_normalization with 100% boundary test coverage.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 8: Module 2 - Deduplication & Quality Framework (Saurav Raj)
    # -------------------------------------------------------------------------
    slide8 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide8, "Member 2 · Saurav Raj (2305734)", "Cryptographic Deduplication & Data Quality Scoring", "Deterministic SHA-256 fingerprinting and automated 0-100 quality scoring.")
    add_slide_footer(slide8, 8)

    add_card(slide8, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "SHA-256 Deduplication (deduplicator.py)", [
        "Core File: backend/app/ingestion/deduplicator.py",
        "Deterministic Attribute Sorting: json.dumps(attributes, sort_keys=True).",
        "Computes fixed 64-character hexadecimal SHA-256 digest per record.",
        "In-Memory Set Lookup: Eliminates duplicates in O(1) constant time.",
        "Deduplicates across both real-time API batches and historical database hashes.",
        "Collision resistance: Mathematically impossible accidental collisions (1 in 2^256).",
    ], accent_color=BLUE_ACCENT)

    add_card(slide8, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Data Quality Scoring Framework (quality.py)", [
        "Calculates objective dataset health on a normalized 0 to 100 score.",
        "Mathematical Deductions Formula:",
        "  • Duplicate Penalty: Up to 30% deduction (duplicates / total * 30).",
        "  • Rejection Penalty: Up to 50% deduction (rejected / total * 50).",
        "  • Empty Row Penalty: Up to 20% deduction (empty / total * 20).",
        "Audited Quality Tiers: Passed (>= 80), Warning (60-79), Failed (< 60).",
        "Audited in Sales Q1 2026: Caught 12 duplicates & 3 invalid rows -> exact 85% score.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 9: Module 3 - Data Warehouse Star Schema (Sarondip Biswas)
    # -------------------------------------------------------------------------
    slide9 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide9, "Member 3 · Sarondip Biswas (2306137)", "Data Warehouse Architecture — Star Schema Modeling", "Optimizing analytical query execution via denormalized facts and dimensions.")
    add_slide_footer(slide9, 9)

    add_card(slide9, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Star Schema Dimensional Architecture", [
        "Core File: spark-jobs/dataflow_etl/warehouse.py & Alembic Migration 0003",
        "Fact Tables at Two Distinct Grains:",
        "  • fact_sales: Line-item grain (one row per product per order).",
        "  • fact_orders: Order grain (aggregated order total, units, shipping).",
        "Dimension Tables: dim_date (calendar), dim_product (Type 1), dim_region (geographic rollup), dim_customer (SCD Type 2).",
        "Replaces 3NF multi-table JOIN bottlenecks with fast surrogate key joins.",
    ], accent_color=INDIGO)

    add_card(slide9, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Set-Based SQL & Idempotency", [
        "Set-Based SQL Loading: Staging tables load straight into warehouse via SQL set operations rather than slow row-by-row loops.",
        "Idempotent Upserts: Uses ON CONFLICT (order_id, product_key) DO NOTHING.",
        "Re-running an ETL pipeline ten times produces the exact same fact counts.",
        "Automated Region Rollup: CASE statement categorizes countries into Americas, EMEA, APAC, and Other.",
        "Alembic Database Migrations: Version-controlled, repeatable schema upgrades.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 10: Module 3 - SCD Type 2 & Materialized Views (Sarondip Biswas)
    # -------------------------------------------------------------------------
    slide10 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide10, "Member 3 · Sarondip Biswas (2306137)", "SCD Type 2 History & Materialized Reporting Views", "Preserving historical customer profiles and accelerating executive KPIs.")
    add_slide_footer(slide10, 10)

    add_card(slide10, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Slowly Changing Dimensions (SCD Type 2)", [
        "Problem: If a customer changes country or tier, Type 1 overwrites history, corrupting past revenue reports.",
        "Type 2 SQL Implementation: Common Table Expression (CTE) detects changes using IS DISTINCT FROM.",
        "Step 1: Closes current active record: SET valid_to = now(), is_current = false.",
        "Step 2: Inserts new active record version: valid_from = now(), is_current = true.",
        "Historical sales stay linked to the past version; new sales link to active version.",
    ], accent_color=BLUE_ACCENT)

    add_card(slide10, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Materialized Views for Sub-10ms KPIs", [
        "rpt_daily_revenue: Daily aggregation of revenue, order count, and units.",
        "rpt_category_revenue: Pre-aggregated revenue distribution across product lines.",
        "rpt_region_revenue: Pre-calculated geographic revenue totals.",
        "Physical Disk Storage: Results stored physically on disk with btree indexes.",
        "Sub-10ms Dashboard Loads: Eliminates expensive runtime aggregations across millions of fact records.",
    ], accent_color=RGBColor(217, 119, 6))

    # -------------------------------------------------------------------------
    # SLIDE 11: Module 3 - Airflow Orchestration (Sarondip Biswas)
    # -------------------------------------------------------------------------
    slide11 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide11, "Member 3 · Sarondip Biswas (2306137)", "Workflow Automation via Apache Airflow 2.9", "Scheduled Directed Acyclic Graphs (DAGs) with dynamic task mapping.")
    add_slide_footer(slide11, 11)

    add_card(slide11, Inches(0.8), Inches(1.9), Inches(3.6), Inches(4.9), "1. Ingestion DAG (dataset_ingestion)", [
        "Schedule: Every 2 minutes (*/2 * * * *).",
        "TaskFlow API with dynamic task mapping.",
        "process.expand(dataset_id=find_pending()): Dynamically creates parallel worker tasks matching pending dataset count.",
        "Executes PySpark clean -> staged parquet -> staging table -> star schema.",
    ], accent_color=INDIGO)

    add_card(slide11, Inches(4.8), Inches(1.9), Inches(3.6), Inches(4.9), "2. Reporting DAG (reporting_refresh)", [
        "Schedule: Hourly.",
        "Refreshes PostgreSQL Materialized Views (REFRESH MATERIALIZED VIEW CONCURRENTLY).",
        "Ensures executive dashboards reflect latest transaction batches without locking tables.",
        "Automatic retry policies with 1-minute backoff.",
    ], accent_color=EMERALD)

    add_card(slide11, Inches(8.8), Inches(1.9), Inches(3.6), Inches(4.9), "3. Quality Monitor (data_quality_monitor)", [
        "Schedule: Daily.",
        "Scans for failed pipeline runs and low quality scores (<60).",
        "Webhook Alerting: Dispatches Slack-compatible JSON failure alerts to alerting webhook.",
        "Maintains complete audit logs in app database.",
    ], accent_color=RGBColor(245, 158, 11))

    # -------------------------------------------------------------------------
    # SLIDE 12: Module 4 - Explainable ML & Forecasting (Hussain Patel)
    # -------------------------------------------------------------------------
    slide12 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide12, "Member 4 · Hussain Patel (23053437)", "Explainable ML: Anomaly Detection & Forecasting", "Transforming stored data into actionable intelligence without black-box models.")
    add_slide_footer(slide12, 12)

    add_card(slide12, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Dual Anomaly Detection (profiling.py)", [
        "Core File: backend/app/services/profiling.py",
        "Method 1: Z-Score Outliers: Measures standard deviations from mean (|z| > 3.0). Identifies extreme spikes under normal distributions.",
        "Method 2: Interquartile Range (IQR) Fences: Non-parametric Tukey fences: [Q1 - 1.5*IQR, Q3 + 1.5*IQR]. Isolates outliers in skewed financial distributions.",
        "Transparent & Defensible: Exposes exact numerical bounds justifying why values were flagged.",
    ], accent_color=INDIGO)

    add_card(slide12, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Time-Series Forecasting Engine", [
        "14-to-60 Day Projection Horizon over daily aggregated volume.",
        "7-Day Rolling Moving Average: Smooths short-term day-of-week seasonality.",
        "Linear Trend Regression: np.polyfit(x, values, 1) calculates trend slope.",
        "Holt-Winters Exponential Smoothing: Statistical modeling on warehouse series.",
        "Identifies macro trend direction: 'upward' vs 'downward' momentum.",
        "In-Memory LRU Caching: Serves forecasts in <10ms from memory.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 13: Module 4 - Data Drift & Security (Hussain Patel)
    # -------------------------------------------------------------------------
    slide13 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide13, "Member 4 · Hussain Patel (23053437)", "Data Drift Detection, Correlations & JWT Security", "Protecting pipeline integrity and securing enterprise REST endpoints.")
    add_slide_footer(slide13, 13)

    add_card(slide13, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Data Drift & Pearson Correlations", [
        "Production Data Drift Analysis (insights.py): Compares the two most recent ingestion runs.",
        "Detects: Added/dropped columns, data-type mutations, row count shifts, and null-ratio divergence (>5%).",
        "Pearson Correlation Matrix: All-pairs linear correlation r in [-1.0, +1.0].",
        "Feature Importance Ranking: Computes correlation |r| against selected target column to identify key drivers.",
    ], accent_color=BLUE_ACCENT)

    add_card(slide13, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Stateless JWT Security & RBAC", [
        "Authentication: Cryptographic JSON Web Tokens (HS256) with bcrypt password hashing.",
        "Stateless Authorization: Token passed in Authorization: Bearer header.",
        "Role-Based Access Control (RBAC): Enforced via FastAPI dependency injection (require_admin, require_any_role).",
        "Admin vs. Analyst: Analysts can view/upload; dataset deletion restricted to Admins.",
        "Interactive Swagger UI: Full OpenAPI documentation at /docs.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 14: Module 5 - Frontend Architecture (Saurav Prakash)
    # -------------------------------------------------------------------------
    slide14 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide14, "Member 5 · Saurav Prakash (2305240)", "Frontend Architecture & Real-Time Monitoring", "Building a modern 12-page reactive analytics dashboard with React 18 & TypeScript.")
    add_slide_footer(slide14, 14)

    add_card(slide14, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "React 18 & TanStack Real-Time Polling", [
        "Core File: frontend/src/pages/DashboardPage.tsx",
        "TanStack React Query manages asynchronous server state.",
        "Live 4-Second Polling: refetchInterval: 4_000 silently updates concurrent ingestion metrics without page reloads.",
        "Mutation Query Invalidation: Triggering an ingestion run instantly invalidates cache, forcing immediate UI updates.",
        "Strict TypeScript Interfaces (types.ts): Eliminates runtime schema mismatch errors.",
    ], accent_color=INDIGO)

    add_card(slide14, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "12-Page SaaS UI & Visual Design System", [
        "Built with Tailwind CSS for clean enterprise styling.",
        "Navigation: Overview, Catalog, Quality, Warehouse, Lineage, Audit, Users.",
        "Dataset Deep Dive (7 Tabs): Overview, Statistics, ML Insights, Quality, Schema, Preview, Lineage.",
        "Recharts Data Visualizations: Responsive SVG bar charts, line graphs, and volume histograms.",
        "Vite Build Optimization: Fast HMR and Rollup code-splitting.",
    ], accent_color=EMERALD)

    # -------------------------------------------------------------------------
    # SLIDE 15: Module 5 - Lineage & Interactive Controls (Saurav Prakash)
    # -------------------------------------------------------------------------
    slide15 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide15, "Member 5 · Saurav Prakash (2305240)", "Interactive Data Lineage & Simulation Controls", "Surfacing end-to-end data provenance and live failure tolerance.")
    add_slide_footer(slide15, 15)

    add_card(slide15, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Interactive Data Lineage DAG (LineageView.tsx)", [
        "Core File: frontend/src/components/LineageView.tsx",
        "Visualizes complete data provenance from raw upload to star schema.",
        "Graph Flow: Source File (S3) -> PySpark ETL -> Staging Parquet -> Star Schema Fact Table.",
        "Dynamic Node Rendering: Custom SVG pulsing connectors show active dependencies.",
        "Guarantees compliance and auditability for enterprise governance.",
    ], accent_color=BLUE_ACCENT)

    add_card(slide15, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Live Failure Simulation & Auth Controls", [
        "Interactive Failure Toggle: 'Simulate Failure (Payments API)' checkbox on dashboard.",
        "Demonstrates real-time state change from COMPLETED to PARTIAL_SUCCESS live on screen.",
        "Client-Side Route Protection: ProtectedRoute component verifies JWT in localStorage.",
        "Role-Aware UI: Hides admin deletion buttons from analyst accounts.",
        "Smooth toast notifications and responsive layout across all resolutions.",
    ], accent_color=RGBColor(245, 158, 11))

    # -------------------------------------------------------------------------
    # SLIDE 16: Conclusion & Future Roadmap
    # -------------------------------------------------------------------------
    slide16 = prs.slides.add_slide(blank_layout)
    add_slide_header(slide16, "Project Summary", "Project Achievements, Key Results & Future Roadmap", "Summary of engineering milestones and vision for next-generation streaming data.")
    add_slide_footer(slide16, 16)

    add_card(slide16, Inches(0.8), Inches(1.9), Inches(5.6), Inches(4.9), "Key Engineering Milestones Achieved", [
        "50% Faster Concurrent Ingestion: asyncio.gather parallel fetching.",
        "Zero Cloud Dependency: Runs locally on SQLite/Disk or scales to S3/Postgres.",
        "100% Cryptographic Deduplication: SHA-256 fingerprinting in O(1) time.",
        "Enterprise Star Schema: Idempotent SQL loading with SCD Type 2 history.",
        "Explainable ML Insights: Real-time Z-score/IQR outliers and trend forecasts.",
        "Live 12-Page Dashboard: TanStack 4s polling and interactive SVG Lineage.",
        "62 Comprehensive Tests: 100% pass rate across all backend modules.",
    ], accent_color=EMERALD)

    add_card(slide16, Inches(6.8), Inches(1.9), Inches(5.7), Inches(4.9), "Future Architectural Enhancements", [
        "Apache Kafka Streaming: Real-time event-driven streaming ingestion.",
        "dbt (data build tool): Modular SQL transformation layer on warehouse.",
        "Great Expectations: Declarative assertion-based data testing framework.",
        "Heavier ML Models: Facebook Prophet / ARIMA time-series forecasting.",
        "Delta Lake / Iceberg: ACID transactional storage on object storage.",
        "Thank You! Questions & Answers welcome.",
    ], accent_color=INDIGO)

    # Save presentation
    desktop_pptx = Path(r"C:\Users\KIIT0001\OneDrive\Desktop\DataFlow_Analytics_Platform_Presentation.pptx")
    prs.save(str(desktop_pptx))
    print(f"Presentation saved successfully to: {desktop_pptx}")

    # Also save inside repo docs
    repo_pptx = Path(__file__).resolve().parent.parent / "docs" / "DataFlow_Analytics_Platform_Presentation.pptx"
    repo_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(repo_pptx))
    print(f"Copy saved to repo docs: {repo_pptx}")


if __name__ == "__main__":
    create_deck()
