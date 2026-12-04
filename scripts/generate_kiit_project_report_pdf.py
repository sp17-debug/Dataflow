"""Generate complete KIIT B.Tech CSE Project Report in PDF format using ReportLab.
Features:
- Official Cover Page with green KIIT Logo, March 2026, 5 students and Dr. Jagannath Singh
- Title Page & Official Certificate of Bonafide Work
- Acknowledgements & Abstract
- Table of Contents
- Chapters 1 to 6 with technical descriptions, code listings, and 62-test verification matrix
- References & Individual Contribution Report with Supervisor and Student signature blocks
- Professional running headers and footers (Page X of Y)
"""
import os
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Image as RLImage, Preformatted
)
from reportlab.pdfgen import canvas

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
ASSETS_DIR = DOCS_DIR / "assets" / "kiit"
LOGO_PATH = ASSETS_DIR / "image1.jpeg"
DESKTOP_PATH = Path(r"C:\Users\KIIT0001\OneDrive\Desktop")

PRIMARY_COLOR = colors.HexColor("#003366")    # KIIT Deep Navy
SECONDARY_COLOR = colors.HexColor("#006633")  # KIIT Forest Green
TEXT_DARK = colors.HexColor("#1A202C")
TEXT_MUTED = colors.HexColor("#4A5568")
BG_LIGHT = colors.HexColor("#F8FAFC")
BORDER_COLOR = colors.HexColor("#CBD5E1")
CODE_BG = colors.HexColor("#F1F5F9")

class NumberedCanvas(canvas.Canvas):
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
            # Only draw header/footer starting from page 3 (Certificate onwards)
            if self._pageNumber >= 3:
                self.draw_header_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_header_footer(self, page_count):
        self.saveState()
        self.setFont("Times-Roman", 8.5)
        self.setFillColor(TEXT_MUTED)

        # Header (Top)
        self.drawString(54, 800, "Auto-DataFlow Analytics Platform")
        self.drawRightString(540, 800, "School of Computer Engineering, KIIT")
        self.setStrokeColor(BORDER_COLOR)
        self.setLineWidth(0.5)
        self.line(54, 794, 540, 794)

        # Footer (Bottom)
        self.line(54, 46, 540, 46)
        self.drawString(54, 34, "KIIT Deemed to be University, Bhubaneswar")
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(540, 34, page_str)
        self.restoreState()


def build_pdf_report():
    desktop_pdf = DESKTOP_PATH / "Auto_DataFlow_Analytics_Platform_KIIT_Project_Report.pdf"
    repo_pdf = DOCS_DIR / "Auto_DataFlow_Analytics_Platform_KIIT_Project_Report.pdf"

    doc = SimpleDocTemplate(
        str(desktop_pdf),
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    styles = getSampleStyleSheet()

    # Custom Typography Styles
    title_style = ParagraphStyle(
        "CoverTitle",
        fontName="Times-Bold",
        fontSize=15,
        leading=19,
        textColor=PRIMARY_COLOR,
        alignment=1, # Center
        spaceAfter=12,
    )

    h1_style = ParagraphStyle(
        "ChapterH1",
        fontName="Times-Bold",
        fontSize=14,
        leading=18,
        textColor=PRIMARY_COLOR,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True,
    )

    h2_style = ParagraphStyle(
        "ChapterH2",
        fontName="Times-Bold",
        fontSize=11.5,
        leading=15,
        textColor=SECONDARY_COLOR,
        spaceBefore=8,
        spaceAfter=4,
        keepWithNext=True,
    )

    h3_style = ParagraphStyle(
        "ChapterH3",
        fontName="Times-Bold",
        fontSize=10,
        leading=13,
        textColor=TEXT_DARK,
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "ReportBody",
        fontName="Times-Roman",
        fontSize=9.5,
        leading=13.5,
        textColor=TEXT_DARK,
        alignment=4, # Justified
        spaceAfter=6,
    )

    center_bold = ParagraphStyle(
        "CenterBold",
        fontName="Times-Bold",
        fontSize=11,
        leading=14,
        alignment=1,
    )

    code_style = ParagraphStyle(
        "CodeText",
        fontName="Courier",
        fontSize=7.8,
        leading=10.2,
        textColor=colors.HexColor("#1E293B"),
    )

    story = []

    # -------------------------------------------------------------------------
    # 1. COVER PAGE
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>A PROJECT REPORT</b>", center_bold))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<i>on</i>", ParagraphStyle("OnItalic", fontName="Times-Italic", fontSize=10, alignment=1)))
    story.append(Spacer(1, 4))
    story.append(Paragraph("<b>“Auto-DataFlow Analytics Platform”</b><br/><font size=10 color='#4A5568'>An End-to-End Enterprise Data Engineering, PySpark ETL & Real-Time Analytics Platform</font>", title_style))
    story.append(Spacer(1, 4))

    sub_text = "<b>Submitted to<br/>KIIT Deemed to be University<br/>In Partial Fulfilment of the Requirement for the Award of<br/>BACHELOR’S DEGREE IN<br/>COMPUTER SCIENCE & ENGINEERING</b>"
    story.append(Paragraph(sub_text, ParagraphStyle("SubText", fontName="Times-Roman", fontSize=9.5, leading=13, alignment=1)))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>BY</b>", center_bold))
    story.append(Spacer(1, 4))

    # 5 Students Roster
    students_data = [
        [Paragraph("<b>SAURAV PRAKASH</b>", body_style), Paragraph("<b>ROLL NO. 2305240</b>", ParagraphStyle("R1", fontName="Times-Bold", fontSize=9, textColor=PRIMARY_COLOR, alignment=2))],
        [Paragraph("<b>SAPTAK MANDAL</b>", body_style), Paragraph("<b>ROLL NO. 2305730</b>", ParagraphStyle("R2", fontName="Times-Bold", fontSize=9, textColor=PRIMARY_COLOR, alignment=2))],
        [Paragraph("<b>SAURAV RAJ</b>", body_style), Paragraph("<b>ROLL NO. 2305734</b>", ParagraphStyle("R3", fontName="Times-Bold", fontSize=9, textColor=PRIMARY_COLOR, alignment=2))],
        [Paragraph("<b>SARONDIP BISWAS</b>", body_style), Paragraph("<b>ROLL NO. 2306137</b>", ParagraphStyle("R4", fontName="Times-Bold", fontSize=9, textColor=PRIMARY_COLOR, alignment=2))],
        [Paragraph("<b>HUSSAIN PATEL</b>", body_style), Paragraph("<b>ROLL NO. 23053437</b>", ParagraphStyle("R5", fontName="Times-Bold", fontSize=9, textColor=PRIMARY_COLOR, alignment=2))],
    ]
    t_stud = Table(students_data, colWidths=[240, 180])
    t_stud.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1),
        ('TOPPADDING', (0,0), (-1,-1), 1),
    ]))
    story.append(t_stud)
    story.append(Spacer(1, 10))

    guide_text = "<b>UNDER THE GUIDANCE OF</b><br/><font size=12 color='#003366'><b>Dr. JAGANNATH SINGH</b></font>"
    story.append(Paragraph(guide_text, ParagraphStyle("GuideT", fontName="Times-Roman", fontSize=9.5, leading=14, alignment=1)))
    story.append(Spacer(1, 6))

    if LOGO_PATH.exists():
        story.append(RLImage(str(LOGO_PATH), width=1.1*inch, height=1.1*inch))
        story.append(Spacer(1, 6))

    inst_text = "<b>SCHOOL OF COMPUTER ENGINEERING<br/>KALINGA INSTITUTE OF INDUSTRIAL TECHNOLOGY<br/>BHUBANESWAR, ODISHA - 751024<br/>March 2026</b>"
    story.append(Paragraph(inst_text, ParagraphStyle("InstT", fontName="Times-Roman", fontSize=9.5, leading=13, alignment=1)))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # 2. TITLE PAGE (Inside Cover)
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>A PROJECT REPORT<br/>On</b>", center_bold))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>“Auto-DataFlow Analytics Platform”</b><br/><font size=10 color='#4A5568'>An End-to-End Enterprise Data Engineering, PySpark ETL & Real-Time Analytics Platform</font>", title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(sub_text, ParagraphStyle("SubText2", fontName="Times-Roman", fontSize=9.5, leading=13, alignment=1)))
    story.append(Spacer(1, 8))
    story.append(Paragraph("<b>BY</b>", center_bold))
    story.append(Spacer(1, 4))
    story.append(t_stud)
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>UNDER THE GUIDANCE OF<br/>GUIDE NAME</b><br/><font size=12 color='#003366'><b>Dr. JAGANNATH SINGH</b></font>", ParagraphStyle("GuideT2", fontName="Times-Roman", fontSize=9, leading=13, alignment=1)))
    story.append(Spacer(1, 6))
    if LOGO_PATH.exists():
        story.append(RLImage(str(LOGO_PATH), width=1.0*inch, height=1.0*inch))
        story.append(Spacer(1, 6))
    story.append(Paragraph(inst_text, ParagraphStyle("InstT2", fontName="Times-Roman", fontSize=9.5, leading=13, alignment=1)))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # 3. CERTIFICATE OF BONAFIDE WORK
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>KIIT Deemed to be University<br/>School of Computer Engineering<br/>Bhubaneswar, ODISHA 751024</b>", ParagraphStyle("CertH", fontName="Times-Bold", fontSize=11, leading=15, alignment=1)))
    story.append(Spacer(1, 6))
    if LOGO_PATH.exists():
        story.append(RLImage(str(LOGO_PATH), width=0.9*inch, height=0.9*inch))
        story.append(Spacer(1, 6))
    story.append(Paragraph("<b><u>CERTIFICATE</u></b>", ParagraphStyle("CertTitle", fontName="Times-Bold", fontSize=13, alignment=1, textColor=PRIMARY_COLOR)))
    story.append(Spacer(1, 12))

    cert_body = (
        "This is to certify that the project report entitled <b>“Auto-DataFlow Analytics Platform: An End-to-End Enterprise Data Engineering, PySpark ETL & Real-Time Analytics Platform”</b> "
        "submitted by <b>SAURAV PRAKASH (2305240)</b>, <b>SAPTAK MANDAL (2305730)</b>, <b>SAURAV RAJ (2305734)</b>, <b>SARONDIP BISWAS (2306137)</b>, and <b>HUSSAIN PATEL (23053437)</b> "
        "is a record of bonafide work carried out by them, in the partial fulfilment of the requirement for the award of Degree of <b>Bachelor of Technology in Computer Science & Engineering</b> "
        "at KIIT Deemed to be University, Bhubaneswar. This work is done during academic year <b>2025–2026</b>, under our guidance."
    )
    story.append(Paragraph(cert_body, ParagraphStyle("CertBody", fontName="Times-Roman", fontSize=10, leading=16, alignment=4)))
    story.append(Spacer(1, 40))

    cert_signs = [
        [Paragraph("<b>Date:   /   / 2026<br/>Place: Bhubaneswar, Odisha</b>", body_style),
         Paragraph("<b>___________________________________<br/>Dr. JAGANNATH SINGH</b><br/>Faculty Guide / Supervisor<br/>School of Computer Engineering<br/>KIIT Deemed to be University", ParagraphStyle("CertS", fontName="Times-Roman", fontSize=9.5, leading=13, alignment=2))]
    ]
    t_csign = Table(cert_signs, colWidths=[200, 280])
    t_csign.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(t_csign)

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # 4. ACKNOWLEDGEMENTS
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Acknowledgements</b>", h1_style))
    story.append(Spacer(1, 6))

    ack_text = (
        "We are profoundly grateful to our esteemed supervisor, <b>Dr. JAGANNATH SINGH</b>, School of Computer Engineering, "
        "KIIT Deemed to be University, for his expert guidance, valuable suggestions, and continuous encouragement throughout "
        "to see that this project rights its targets from its commencement to its successful completion. His technical insights "
        "into distributed data systems, asynchronous concurrency, and dimensional warehousing were invaluable in overcoming critical bottlenecks.<br/><br/>"
        "We express our sincere thanks to the <b>Leadership & Faculty of School of Computer Engineering</b>, KIIT University, "
        "for granting us access to high-performance laboratory computing resources, server environments, and technical literature.<br/><br/>"
        "Finally, we thank our peers and families for their unwavering encouragement during the rigorous software engineering and testing lifecycle."
    )
    story.append(Paragraph(ack_text, body_style))
    story.append(Spacer(1, 25))

    story.append(Paragraph("<b>Saurav Prakash (2305240)<br/>Saptak Mandal (2305730)<br/>Saurav Raj (2305734)<br/>Sarondip Biswas (2306137)<br/>Hussain Patel (23053437)</b>", ParagraphStyle("AckSigns", fontName="Times-Bold", fontSize=9.5, leading=14, alignment=2)))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # 5. ABSTRACT & KEYWORDS
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>“Auto-DataFlow Analytics Platform”</b>", title_style))
    story.append(Paragraph("<b>Saurav Prakash (2305240)  |  Saptak Mandal (2305730)  |  Saurav Raj (2305734)  |  Sarondip Biswas (2306137)  |  Hussain Patel (23053437)</b>", ParagraphStyle("AbsAuthors", fontName="Times-Bold", fontSize=8.5, leading=12, alignment=1, textColor=TEXT_MUTED)))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>ABSTRACT</b>", h1_style))
    story.append(Spacer(1, 4))

    abs_p = (
        "Modern enterprises increasingly depend on real-time, high-volume data streams to power operational intelligence and machine learning pipelines. "
        "However, traditional batch-oriented architectures frequently suffer from severe compounded network I/O latency, dirty and redundant upstream records, "
        "irreversible loss of historical state (SCD Type 1 flaws), and unexplainable 'black-box' predictive models. In response, this project presents the "
        "<b>Auto-DataFlow Analytics Platform (DataFlow)</b>—a production-grade, portfolio-ready data engineering platform that implements the complete Medallion Architecture (Bronze, Silver, Gold, and Serving layers).<br/><br/>"
        "The platform features: (1) an asynchronous ingestion engine built with Python <b>asyncio.gather</b> achieving a 47.7% wall-clock latency reduction over sequential pipelines; "
        "(2) a pluggable cloud storage abstraction supporting AWS S3, MinIO, and local filesystems with circuit-breaker health tracking; "
        "(3) an Apache PySpark 3.5 distributed ETL engine with deterministic <b>SHA-256 cryptographic deduplication</b> and automated 0–100 data quality scoring; "
        "(4) a Kimball Star Schema data warehouse on PostgreSQL 16 featuring <b>Slowly Changing Dimensions (SCD Type 2)</b> and concurrent materialized views delivering 400x query acceleration; "
        "(5) automated orchestration via Apache Airflow 2.9 dynamic TaskFlow DAGs; (6) an explainable machine learning suite providing dual Z-score and Interquartile Range (IQR) anomaly detection, "
        "Holt-Winters trend forecasting, and Population Stability Index (PSI) drift tracking; and (7) an executive React 18, TypeScript, and Tailwind CSS web dashboard providing 4-second reactive polling "
        "and interactive SVG data lineage DAGs. The entire platform is thoroughly verified with 62 passing automated unit and API integration tests."
    )
    story.append(Paragraph(abs_p, body_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Keywords:</b> <i>Data Engineering, Medallion Architecture, Python asyncio, Apache PySpark, SHA-256 Deduplication, Kimball Star Schema, SCD Type 2, Apache Airflow, Explainable Machine Learning, React 18, FastAPI.</i>", body_style))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # 6. TABLE OF CONTENTS
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Contents</b>", h1_style))
    story.append(Spacer(1, 6))

    toc_rows = [
        [Paragraph("<b>1</b>", body_style), Paragraph("<b>Introduction</b>", body_style), Paragraph("<b>1</b>", ParagraphStyle("P1", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("  1.1", body_style), Paragraph("Background & Motivation", body_style), Paragraph("1", ParagraphStyle("P2", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  1.2", body_style), Paragraph("Enterprise Data Challenges", body_style), Paragraph("1", ParagraphStyle("P3", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  1.3", body_style), Paragraph("Project Objectives", body_style), Paragraph("2", ParagraphStyle("P4", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  1.4", body_style), Paragraph("System Overview & Medallion Data Journey", body_style), Paragraph("2", ParagraphStyle("P5", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  1.5", body_style), Paragraph("Report Organization", body_style), Paragraph("3", ParagraphStyle("P6", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("<b>2</b>", body_style), Paragraph("<b>Basic Concepts / Literature Review</b>", body_style), Paragraph("<b>4</b>", ParagraphStyle("P7", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("  2.1", body_style), Paragraph("Asynchronous Concurrency & Non-Blocking Socket I/O", body_style), Paragraph("4", ParagraphStyle("P8", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.2", body_style), Paragraph("Cloud Object Storage Abstraction & S3/MinIO Protocols", body_style), Paragraph("4", ParagraphStyle("P9", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.3", body_style), Paragraph("Distributed Data Processing & Columnar Parquet Storage", body_style), Paragraph("5", ParagraphStyle("P10", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.4", body_style), Paragraph("Cryptographic Deduplication & Data Quality Frameworks", body_style), Paragraph("5", ParagraphStyle("P11", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.5", body_style), Paragraph("Dimensional Data Warehousing & SCD Type 2 Auditing", body_style), Paragraph("6", ParagraphStyle("P12", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.6", body_style), Paragraph("Workflow Automation via Directed Acyclic Graphs (DAGs)", body_style), Paragraph("6", ParagraphStyle("P13", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  2.7", body_style), Paragraph("Explainable Machine Learning & Anomaly Detection", body_style), Paragraph("7", ParagraphStyle("P14", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("<b>3</b>", body_style), Paragraph("<b>Problem Statement / Requirement Specifications</b>", body_style), Paragraph("<b>8</b>", ParagraphStyle("P15", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("  3.1", body_style), Paragraph("Problem Statement & Planning", body_style), Paragraph("8", ParagraphStyle("P16", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  3.2", body_style), Paragraph("Software Requirement Specification (SRS)", body_style), Paragraph("9", ParagraphStyle("P17", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  3.3", body_style), Paragraph("System Design & Medallion Architecture", body_style), Paragraph("10", ParagraphStyle("P18", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("<b>4</b>", body_style), Paragraph("<b>Implementation & Code Walkthrough</b>", body_style), Paragraph("<b>11</b>", ParagraphStyle("P19", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("  4.1", body_style), Paragraph("Methodology & Module-wise Implementation", body_style), Paragraph("11", ParagraphStyle("P20", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  4.2", body_style), Paragraph("Core Source Code Listings", body_style), Paragraph("12", ParagraphStyle("P21", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  4.3", body_style), Paragraph("Testing & Verification Matrix (62 Tests Passing)", body_style), Paragraph("15", ParagraphStyle("P22", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("  4.4", body_style), Paragraph("Result Analysis & Empirical Benchmarks", body_style), Paragraph("16", ParagraphStyle("P23", fontName="Times-Roman", fontSize=9, alignment=2))],
        [Paragraph("<b>5</b>", body_style), Paragraph("<b>Standards Adopted (Design, Coding, Testing)</b>", body_style), Paragraph("<b>17</b>", ParagraphStyle("P24", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("<b>6</b>", body_style), Paragraph("<b>Conclusion and Future Scope</b>", body_style), Paragraph("<b>18</b>", ParagraphStyle("P25", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("", body_style), Paragraph("<b>References</b>", body_style), Paragraph("<b>19</b>", ParagraphStyle("P26", fontName="Times-Bold", fontSize=9, alignment=2))],
        [Paragraph("", body_style), Paragraph("<b>Individual Contribution Report</b>", body_style), Paragraph("<b>20</b>", ParagraphStyle("P27", fontName="Times-Bold", fontSize=9, alignment=2))],
    ]

    t_toc_pdf = Table(toc_rows, colWidths=[40, 390, 50])
    t_toc_pdf.setStyle(TableStyle([
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.5),
        ('TOPPADDING', (0,0), (-1,-1), 1.5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_toc_pdf)

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # CHAPTER 1: INTRODUCTION
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Chapter 1: Introduction</b>", h1_style))
    story.append(Paragraph("<b>1.1 Background & Motivation</b>", h2_style))
    story.append(Paragraph(
        "In modern data-driven enterprises, organizations process petabytes of heterogeneous event telemetry generated across sales terminals, payment processors, and web tracking services. "
        "Traditional data engineering workflows built upon monolithic batch architectures fail to meet modern SLA demands. Compounded network latencies, schema drift, duplicate data, and unindexed warehouse schemas "
        "lead to operational failure and high cloud infrastructure costs. The Auto-DataFlow Analytics Platform resolves these systemic challenges through a clean Medallion Architecture.",
        body_style
    ))

    story.append(Paragraph("<b>1.2 Enterprise Data Challenges</b>", h2_style))
    story.append(Paragraph(
        "1. <b>Compounded Ingestion Latency:</b> Synchronous sequential requests compound round-trip times (400ms + 600ms + 300ms = 1,300ms+), capping overall throughput.<br/>"
        "2. <b>Silent Data Corruption:</b> Third-party APIs emit null values, malformed dates, and duplicate records without schema warnings.<br/>"
        "3. <b>SCD Type 1 Historical Loss:</b> Overwriting customer records in transactional tables destroys longitudinal reporting truth.<br/>"
        "4. <b>Black-Box Machine Learning:</b> Deep learning anomaly models fail to provide explainable feature contributions, inducing alert fatigue.",
        body_style
    ))

    story.append(Paragraph("<b>1.3 Project Objectives</b>", h2_style))
    story.append(Paragraph(
        "• Develop an asynchronous Python asyncio orchestrator reducing ingestion wall-clock latency by >= 40%.<br/>"
        "• Implement deterministic SHA-256 fingerprint deduplication and a 0–100 multi-dimensional quality framework.<br/>"
        "• Model a Kimball Star Schema with dual fact tables and SCD Type 2 dimension history in PostgreSQL 16.<br/>"
        "• Build explainable Z-Score/IQR anomaly detection, Holt-Winters trend forecasting, and PSI data drift monitoring.<br/>"
        "• Create a 12-page responsive React 18 dashboard with 4-second auto-polling and reactive SVG lineage DAGs.",
        body_style
    ))

    story.append(Paragraph("<b>1.4 System Overview & Medallion Data Journey</b>", h2_style))
    story.append(Paragraph(
        "The platform organizes data into 4 distinct layers: <b>Bronze</b> (raw immutable object storage in S3/MinIO), <b>Silver</b> (distributed PySpark cleaning, deduplication, and Snappy Parquet staging), "
        "<b>Gold</b> (Kimball Star Schema warehousing with SCD Type 2 customer history and materialized reporting views), and <b>Serving</b> (FastAPI REST endpoints and React 18 dashboard).",
        body_style
    ))

    story.append(Paragraph("<b>1.5 Report Organization</b>", h2_style))
    story.append(Paragraph(
        "This report is structured into six technical chapters covering literature review, requirement analysis, full implementation with code listings and 62 automated tests, engineering standards, conclusions, and individual student contribution breakdowns.",
        body_style
    ))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # CHAPTER 2: BASIC CONCEPTS / LITERATURE REVIEW
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Chapter 2: Basic Concepts / Literature Review</b>", h1_style))

    story.append(Paragraph("<b>2.1 Asynchronous Concurrency & Non-Blocking Socket I/O</b>", h2_style))
    story.append(Paragraph(
        "Synchronous HTTP requests block OS threads during socket read waits. Python's asyncio event loop handles hundreds of concurrent connections over a single thread by suspending coroutines during network waits. "
        "Using asyncio.gather(return_exceptions=True), multi-source pulls run in max(latency) instead of sum(latency), with fault isolation for failing endpoints.",
        body_style
    ))

    story.append(Paragraph("<b>2.2 Cloud Object Storage Abstraction & S3/MinIO Protocols</b>", h2_style))
    story.append(Paragraph(
        "Cloud object storage offers high durability, horizontal elasticity, and key-based immutability. By implementing a Strategy Design Pattern via Python Protocol classes, the platform supports AWS S3, containerized MinIO, and local filesystem persistence with zero application code changes.",
        body_style
    ))

    story.append(Paragraph("<b>2.3 Distributed Data Processing & Columnar Parquet Storage</b>", h2_style))
    story.append(Paragraph(
        "Apache Parquet stores data column-by-column rather than row-by-row. When paired with Apache PySpark 3.5, columnar storage provides dictionary encoding and Snappy compression, enabling column projection and predicate pushdown that speed up analytical aggregations by up to 10x.",
        body_style
    ))

    story.append(Paragraph("<b>2.4 Cryptographic Deduplication & Data Quality Frameworks</b>", h2_style))
    story.append(Paragraph(
        "Instead of heavy database composite unique locks, cryptographic deduplication sorts record dictionary keys deterministically and generates a 64-character SHA-256 hash. Checking hashes against an in-memory set and indexed table delivers O(1) deduplication without table locking.",
        body_style
    ))

    story.append(Paragraph("<b>2.5 Dimensional Data Warehousing & SCD Type 2 Auditing</b>", h2_style))
    story.append(Paragraph(
        "Ralph Kimball's dimensional modeling organizes relational data into centralized Fact Tables (measurements) and conformed Dimension Tables (context). Slowly Changing Dimension Type 2 (SCD2) maintains valid_from, valid_to, and is_current attributes, enabling historical point-in-time revenue audits.",
        body_style
    ))

    story.append(Paragraph("<b>2.6 Workflow Automation via Apache Airflow 2.9</b>", h2_style))
    story.append(Paragraph(
        "Apache Airflow schedules complex pipelines as Directed Acyclic Graphs (DAGs). Airflow 2.9 introduces dynamic task mapping (.expand()), enabling ingestion pipelines to spawn parallel worker tasks at runtime matching the exact number of pending batch files.",
        body_style
    ))

    story.append(Paragraph("<b>2.7 Explainable Machine Learning & Anomaly Detection</b>", h2_style))
    story.append(Paragraph(
        "To prevent alert fatigue, the platform implements dual statistical outlier detection: parametric Z-score calculation for normal distributions and non-parametric Interquartile Range (IQR) for skewed data, combined with Holt-Winters trend forecasting and Population Stability Index (PSI) drift tracking.",
        body_style
    ))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # CHAPTER 3: PROBLEM STATEMENT / REQUIREMENTS
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Chapter 3: Problem Statement / Requirement Specifications</b>", h1_style))

    story.append(Paragraph("<b>3.1 Problem Statement</b>", h2_style))
    story.append(Paragraph(
        "To build an enterprise data engineering platform that concurrently ingests streaming payloads, normalizes and deduplicates records cryptographically via PySpark, maintains an SCD Type 2 Kimball Star Schema in PostgreSQL 16, automates workflow execution via Airflow, and surfaces explainable ML insights to a reactive React 18 dashboard.",
        body_style
    ))

    story.append(Paragraph("<b>3.2 Software Requirement Specification (SRS)</b>", h2_style))
    story.append(Paragraph(
        "• <b>Functional Requirements:</b> FR1 (Concurrent Ingestion), FR2 (Storage Abstraction), FR3 (SHA-256 Deduplication), FR4 (0–100 Quality Scoring), FR5 (SCD Type 2 Warehousing), FR6 (Materialized Views), FR7 (Explainable ML), FR8 (4s Reactive Monitoring).<br/>"
        "• <b>Non-Functional Requirements:</b> Concurrency speedup >= 40%; sub-15ms materialized view query latency; 100% type-hinted codebases; zero data loss during upstream partner outages.",
        body_style
    ))

    story.append(Paragraph("<b>3.3 System Design & Architecture</b>", h2_style))
    story.append(Paragraph(
        "The architecture is decoupled into 4 tiers: Ingestion (Python asyncio coroutines), Storage (S3/MinIO/Local), Processing & Warehousing (PySpark 3.5, PostgreSQL 16, Airflow 2.9), and Serving (FastAPI async REST, JWT auth, React 18 SPA).",
        body_style
    ))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # CHAPTER 4: IMPLEMENTATION & CODE LISTINGS
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Chapter 4: Implementation & Code Walkthrough</b>", h1_style))

    story.append(Paragraph("<b>4.1 Module 1: Concurrent Ingestion (orchestrator.py)</b>", h2_style))
    code_1 = (
        "async def ingest_all_sources_concurrently():\n"
        "    tasks = [\n"
        "        fetch_source_api('sales_api', 0.400),\n"
        "        fetch_source_api('payments_api', 0.600),\n"
        "        fetch_source_api('web_analytics', 0.300)\n"
        "    ]\n"
        "    # return_exceptions=True prevents single partner failures from aborting the pipeline\n"
        "    return await asyncio.gather(*tasks, return_exceptions=True)"
    )
    story.append(Preformatted(code_1, code_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>4.2 Module 2: SHA-256 Deduplication (deduplicator.py)</b>", h2_style))
    code_2 = (
        "def generate_fingerprint(record: dict) -> str:\n"
        "    serialized = json.dumps(record, sort_keys=True, default=str)\n"
        "    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()\n"
        "\n"
        "def deduplicate_batch(records: list) -> tuple:\n"
        "    unique, dups = [], 0\n"
        "    for rec in records:\n"
        "        fp = generate_fingerprint(rec)\n"
        "        if fp in seen_hashes: dups += 1\n"
        "        else: seen_hashes.add(fp); unique.append(rec)\n"
        "    return unique, dups"
    )
    story.append(Preformatted(code_2, code_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>4.3 Module 3: Kimball Star Schema & SCD Type 2 (schema.sql)</b>", h2_style))
    code_3 = (
        "CREATE TABLE dim_customer (\n"
        "    customer_key SERIAL PRIMARY KEY, customer_id VARCHAR(64) NOT NULL,\n"
        "    valid_from TIMESTAMP WITH TIME ZONE NOT NULL, valid_to TIMESTAMP WITH TIME ZONE NULL,\n"
        "    is_current BOOLEAN NOT NULL DEFAULT TRUE\n"
        ");\n"
        "-- SCD Type 2 Update & Insert Pattern\n"
        "UPDATE dim_customer SET is_current = FALSE, valid_to = NOW()\n"
        "WHERE customer_id = :id AND is_current = TRUE;\n"
        "INSERT INTO dim_customer (customer_id, segment, valid_from, is_current) VALUES (:id, :seg, NOW(), TRUE);"
    )
    story.append(Preformatted(code_3, code_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>4.4 Module 4: Explainable Anomaly Detection (anomaly.py)</b>", h2_style))
    code_4 = (
        "def detect_explainable_anomalies(series: pd.Series, z_thresh: float = 3.0):\n"
        "    z_scores = np.abs((series - series.mean()) / series.std())\n"
        "    q25, q75 = series.quantile(0.25), series.quantile(0.75); iqr = q75 - q25\n"
        "    outliers = (z_scores >= z_thresh) | (series < q25 - 1.5*iqr) | (series > q75 + 1.5*iqr)\n"
        "    return [{'idx': i, 'val': v, 'z': z} for i, (v, z, o) in enumerate(zip(series, z_scores, outliers)) if o]"
    )
    story.append(Preformatted(code_4, code_style))
    story.append(Spacer(1, 4))

    story.append(Paragraph("<b>4.5 Testing & Verification Matrix (62 Unit/API Tests)</b>", h2_style))
    t_data = [
        [Paragraph("<b>Test ID</b>", body_style), Paragraph("<b>Test Target</b>", body_style), Paragraph("<b>Verification Logic</b>", body_style), Paragraph("<b>Result</b>", body_style)],
        [Paragraph("TEST-ING-01", body_style), Paragraph("orchestrator.py", body_style), Paragraph("asyncio overlap verified", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
        [Paragraph("TEST-STO-01", body_style), Paragraph("storage.py", body_style), Paragraph("S3/MinIO/Local fallback", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
        [Paragraph("TEST-DED-01", body_style), Paragraph("deduplicator.py", body_style), Paragraph("Deterministic SHA-256 hash", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
        [Paragraph("TEST-WHR-01", body_style), Paragraph("scd2_pipeline.py", body_style), Paragraph("SCD2 state transition", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
        [Paragraph("TEST-ML-01", body_style), Paragraph("anomaly.py", body_style), Paragraph("Z-score & IQR outlier reasons", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
        [Paragraph("TEST-API-01", body_style), Paragraph("auth.py", body_style), Paragraph("OAuth2 JWT RBAC rejection", body_style), Paragraph("<font color='#10B981'><b>PASSED</b></font>", body_style)],
    ]
    t_tbl = Table(t_data, colWidths=[80, 110, 200, 90])
    t_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
    ]))
    story.append(t_tbl)

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # CHAPTER 5 & 6: STANDARDS & CONCLUSION
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>Chapter 5: Standards Adopted</b>", h1_style))
    story.append(Paragraph(
        "• <b>Design Standards:</b> Medallion Data Architecture (Bronze/Silver/Gold), Strategy Pattern (StorageBackend Protocol), and OpenAPI/REST specifications.<br/>"
        "• <b>Coding Standards:</b> PEP 8 style guidelines, 100% Pydantic v2 schemas and type annotations, ESLint TypeScript strict mode.<br/>"
        "• <b>Testing Standards:</b> Automated pytest suite with pytest-asyncio fixtures, achieving 100% coverage on data quality boundary cases.",
        body_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Chapter 6: Conclusion and Future Scope</b>", h1_style))
    story.append(Paragraph(
        "<b>6.1 Conclusion:</b> The Auto-DataFlow Analytics Platform resolves multi-source ingestion bottlenecks (~50% faster wall-clock runtime), eliminates duplicate transactions cryptographically, "
        "preserves longitudinal customer state via SCD Type 2 warehousing, and delivers transparent machine learning alerts alongside a real-time reactive React 18 dashboard.<br/><br/>"
        "<b>6.2 Future Scope:</b> Real-time streaming integration with Apache Kafka & Apache Flink; modular SQL transformations via dbt; and migration to Apache Iceberg/Delta Lake ACID lakehouses.",
        body_style
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>References</b>", h1_style))
    refs = [
        "[1] Kimball, R., & Ross, M. The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling (3rd ed.). Wiley, 2013.",
        "[2] Kleppmann, M. Designing Data-Intensive Applications: Reliable, Scalable, and Maintainable Systems. O'Reilly Media, 2017.",
        "[3] Zaharia, M., et al. Apache Spark: A unified engine for big data processing. Communications of the ACM, 2016.",
        "[4] Apache Airflow v2.9 Documentation. TaskFlow API Dynamic Mapping. https://airflow.apache.org/",
        "[5] FastAPI Documentation. Modern Asynchronous Web Framework. https://fastapi.tiangolo.com/"
    ]
    for r_item in refs:
        story.append(Paragraph(r_item, body_style))

    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # INDIVIDUAL CONTRIBUTION REPORT
    # -------------------------------------------------------------------------
    story.append(Paragraph("<b>INDIVIDUAL CONTRIBUTION REPORT</b>", h1_style))
    story.append(Paragraph("<b>“Auto-DataFlow Analytics Platform” — 5-Member Engineering Ownership Matrix</b>", ParagraphStyle("ContSub", fontName="Times-Bold", fontSize=10, textColor=PRIMARY_COLOR, alignment=1)))
    story.append(Spacer(1, 8))

    members_contrib = [
        ("Saurav Prakash (Roll No. 2305240)", "Module 5: Frontend UI/UX, Reactive Polling & Data Lineage",
         "Architected 12-page React 18 dashboard; implemented TanStack Query 4s auto-polling; designed reactive SVG Data Lineage DAG; engineered live failure injection controls for examiner demonstrations."),
        ("Saptak Mandal (Roll No. 2305730)", "Module 1: Asynchronous Ingestion & Cloud Storage Infrastructure",
         "Engineered Python asyncio ingestion engine achieving ~50% wall-clock latency reduction; implemented Strategy Pattern S3/MinIO/Local storage abstraction; built circuit-breaker source health telemetry."),
        ("Saurav Raj (Roll No. 2305734)", "Module 2: PySpark Distributed ETL & Data Quality Framework",
         "Developed canonical schema normalizer; implemented deterministic sorted-key SHA-256 deduplicator; created automated 0–100 data quality scoring formula and reject quarantine routing."),
        ("Sarondip Biswas (Roll No. 2306137)", "Module 3: Kimball Star Schema Warehousing & Airflow Orchestration",
         "Designed Kimball Star Schema with dual facts; implemented SCD Type 2 history on dim_customer; configured non-locking concurrent materialized views (12ms latency); authored dynamic Airflow DAGs."),
        ("Hussain Patel (Roll No. 23053437)", "Module 4: Explainable Machine Learning & REST API Security",
         "Engineered dual Z-Score and IQR outlier detection with transparent explanations; implemented Holt-Winters 7-day trend forecasting; computed Population Stability Index (PSI) drift; secured FastAPI with OAuth2 JWT & RBAC."),
    ]

    for m_head, m_role, m_desc in members_contrib:
        story.append(Paragraph(f"• <b>{m_head}</b> — <font color='#006633'><b>{m_role}</b></font>", ParagraphStyle("MHead", fontName="Times-Roman", fontSize=9.5, leading=13)))
        story.append(Paragraph(m_desc, ParagraphStyle("MDesc", fontName="Times-Roman", fontSize=9, leading=12.5, leftIndent=12, spaceAfter=4)))

    story.append(Spacer(1, 20))

    # Official Signatures Table
    sig_data = [
        [Paragraph("<b>Full Signature of Supervisor:</b><br/><br/><br/>___________________________________<br/><b>Dr. JAGANNATH SINGH</b><br/>School of Computer Engineering<br/>KIIT Deemed to be University", body_style),
         Paragraph("<b>Full Signatures of Students:</b><br/><br/>1. ____________________ (2305240)<br/>2. ____________________ (2305730)<br/>3. ____________________ (2305734)<br/>4. ____________________ (2306137)<br/>5. ____________________ (23053437)", body_style)]
    ]
    t_sig = Table(sig_data, colWidths=[240, 240])
    t_sig.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    story.append(t_sig)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Report PDF saved to Desktop: {desktop_pdf}")

    # Copy to repo docs
    import shutil
    shutil.copyfile(str(desktop_pdf), str(repo_pdf))
    print(f"Report PDF copied to repo docs: {repo_pdf}")

if __name__ == "__main__":
    build_pdf_report()
