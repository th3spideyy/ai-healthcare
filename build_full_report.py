import os
import html
import subprocess
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


class ReportBuilder:
    """Builds both a formatted DOCX and a matching print-ready HTML/PDF simultaneously."""

    def __init__(self):
        self.doc = Document()
        for section in self.doc.sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.0)
            section.left_margin = Inches(1.1)
            section.right_margin = Inches(1.0)
            fp = section.footer.paragraphs[0]
            fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            fr = fp.add_run()
            fr.font.name = "Times New Roman"
            fr.font.size = Pt(10)
            fld1 = OxmlElement("w:fldChar")
            fld1.set(qn("w:fldCharType"), "begin")
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = "PAGE"
            fld2 = OxmlElement("w:fldChar")
            fld2.set(qn("w:fldCharType"), "end")
            fr._r.extend([fld1, instr, fld2])

        self.html_parts = ["""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>MediCare AI Project Report</title>
<style>
  @page { size: A4; margin: 22mm 20mm 22mm 24mm; }
  body { font-family: 'Times New Roman', Times, serif; font-size: 12pt; line-height: 1.65; color: #111; margin: 0; }
  .page-break { page-break-after: always; }
  .center { text-align: center; }
  h1.chapter { font-size: 16pt; font-weight: bold; text-align: center; margin-top: 8px; margin-bottom: 18px; }
  h2 { font-size: 13pt; font-weight: bold; color: #155c73; margin-top: 18px; margin-bottom: 6px; }
  p { text-align: justify; margin: 0 0 11px 0; }
  ul { margin: 6px 0 12px 22px; }
  li { margin-bottom: 6px; text-align: justify; }
  table { width: 100%; border-collapse: collapse; margin: 12px 0 18px 0; font-size: 10.5pt; }
  th, td { border: 1px solid #333; padding: 7px 9px; vertical-align: top; }
  th { background: #155c73; color: #fff; text-align: center; font-weight: bold; }
  tr:nth-child(even) td { background: #f4f9fa; }
  .fig { text-align: center; margin: 16px 0 20px 0; page-break-inside: avoid; }
  .fig img { max-width: 96%; max-height: 460px; border: 1px solid #dce9ef; border-radius: 6px; }
  .fig-cap { font-style: italic; font-size: 10.5pt; margin-top: 6px; }
</style>
</head>
<body>
"""]

    def page_break(self):
        self.doc.add_page_break()
        self.html_parts.append('<div class="page-break"></div>')

    def heading_centered(self, text, size=16, space_before=10, space_after=12):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
        esc = html.escape(text).replace("\n", "<br>")
        self.html_parts.append(f'<h1 class="chapter" style="font-size:{size}pt;">{esc}</h1>')

    def subheading(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.color.rgb = RGBColor(0x15, 0x5C, 0x73)
        self.html_parts.append(f"<h2>{html.escape(text)}</h2>")

    def body(self, text, bold_prefix=None, align="justify"):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if align == "center" else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(7)
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.name = "Times New Roman"
            rb.font.size = Pt(12)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        bp = f"<strong>{html.escape(bold_prefix)}</strong>" if bold_prefix else ""
        cls = ' class="center"' if align == "center" else ""
        self.html_parts.append(f"<p{cls}>{bp}{html.escape(text).replace(chr(10), '<br>')}</p>")

    def bullets(self, items):
        self.html_parts.append("<ul>")
        for bp, text in items:
            p = self.doc.add_paragraph(style="List Bullet")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(5)
            if bp:
                rb = p.add_run(bp)
                rb.bold = True
                rb.font.name = "Times New Roman"
                rb.font.size = Pt(12)
            r = p.add_run(text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(12)
            bp_html = f"<strong>{html.escape(bp)}</strong>" if bp else ""
            self.html_parts.append(f"<li>{bp_html}{html.escape(text)}</li>")
        self.html_parts.append("</ul>")

    def table(self, headers, rows, col_widths=None):
        tbl = self.doc.add_table(rows=1 + len(rows), cols=len(headers))
        tbl.style = "Table Grid"
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(headers):
            c = tbl.rows[0].cells[i]
            c.text = ""
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h)
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="155C73"/>'))
        for r_idx, row in enumerate(rows):
            for c_idx, val in enumerate(row):
                c = tbl.rows[r_idx + 1].cells[c_idx]
                c.text = ""
                r = c.paragraphs[0].add_run(str(val))
                r.font.name = "Times New Roman"
                r.font.size = Pt(10.5)
                if r_idx % 2 == 1:
                    c._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F9FA"/>'))
        if col_widths:
            for row in tbl.rows:
                for idx, w in enumerate(col_widths):
                    row.cells[idx].width = Inches(w)
        self.doc.add_paragraph()

        th_html = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
        tr_html = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(v)).replace(chr(10), '<br>')}</td>" for v in row) + "</tr>"
            for row in rows
        )
        self.html_parts.append(f"<table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table>")

    def figure(self, img_path, caption, width_in=6.2):
        if os.path.exists(img_path):
            p_img = self.doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.add_run().add_picture(img_path, width=Inches(width_in))
            p_cap = self.doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_after = Pt(10)
            r = p_cap.add_run(caption)
            r.italic = True
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)

            abs_img = os.path.abspath(img_path)
            self.html_parts.append(
                f'<div class="fig"><img src="file://{abs_img}" alt="{html.escape(caption)}">'
                f'<div class="fig-cap">{html.escape(caption)}</div></div>'
            )

    def save_all(self, docx_path="MediCare_AI_Project_Report.docx", pdf_path="MediCare_AI_Project_Report.pdf"):
        self.doc.save(docx_path)
        self.html_parts.append("</body></html>")
        html_path = os.path.abspath("report_assets/full_report.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.html_parts))
        subprocess.run([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={os.path.abspath(pdf_path)}",
            f"file://{html_path}",
        ], check=True)


def generate():
    rb = ReportBuilder()

    # ==========================================================================
    # TITLE PAGE
    # ==========================================================================
    rb.heading_centered("MediCare AI:\nAn Intelligent Healthcare Assistant Platform", size=22, space_before=36, space_after=24)
    rb.body("Submitted to", bold_prefix="", align="center")
    rb.body(
        "International Institute of Professional Studies\nDevi Ahilya Vishwavidyalaya\nIndore, M.P.",
        bold_prefix="", align="center"
    )
    rb.body("By\nAakash Evane (IT-2K23-01)\nAditya Singh (IT-2K23-05)\nVII Semester", align="center")
    rb.body(
        "In Partial fulfilment of the requirements for the award of the Degree in\n"
        "Master of Technology (IT)\n[(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)]",
        align="center"
    )
    rb.body("Under the Supervision of", align="center")
    rb.table(
        ["Faculty Guide", "Institution"],
        [["Dr. Rupesh Sendre\nProject Guide", "International Institute of Professional Studies\nIIPS-DAVV, Indore (M.P.)"]],
        col_widths=[3.1, 3.2],
    )
    rb.body("Year: 2026", align="center")
    rb.page_break()

    # ==========================================================================
    # DECLARATION
    # ==========================================================================
    rb.heading_centered("DECLARATION", size=16)
    rb.body(
        'We hereby declare that the project entitled “MediCare AI: An Intelligent Healthcare Assistant Platform” '
        'which is submitted by us for the partial fulfilment of the requirement for the award of Master of '
        'Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] Semester VII to International Institute '
        'of Professional Studies, Devi Ahilya Vishwavidyalaya, Indore comprises of our own work and has not been '
        'submitted anywhere else and due acknowledgement has been made in text to all other material used.'
    )
    rb.body("\n\nSignature of Students:\n1. Aakash Evane (IT-2K23-01)\n2. Aditya Singh (IT-2K23-05)\n\nDate: 01/12/2026\nPlace: Indore")
    rb.page_break()

    # ==========================================================================
    # PROJECT APPROVAL SHEET
    # ==========================================================================
    rb.heading_centered("PROJECT APPROVAL SHEET", size=16)
    rb.body(
        'It is to certify that we have examined the dissertation on “MediCare AI: An Intelligent Healthcare '
        'Assistant Platform”, submitted by Aakash Evane (IT-2K23-01) and Aditya Singh (IT-2K23-05) to the '
        'International Institute of Professional Studies, DAVV, Indore and hereby accord our approval of it as a '
        'study carried out and presented in a manner required for its acceptance in partial fulfillment for the '
        'award of the degree of “Master of Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] VII Semester”.'
    )
    rb.table(
        ["Internal Examiner", "External Examiner"],
        [[
            "Signature: ______________________\n\nName: Dr. Rupesh Sendre\n\nDate: __________________________",
            "Signature: ______________________\n\nName: __________________________\n\nDate: __________________________"
        ]],
        col_widths=[3.15, 3.15],
    )
    rb.page_break()

    # ==========================================================================
    # ACKNOWLEDGEMENT
    # ==========================================================================
    rb.heading_centered("ACKNOWLEDGEMENT", size=16)
    rb.body(
        "We have put in considerable effort into this project. However, it would not have been possible without "
        "the kind support and help of many individuals and our institution. We would like to extend our sincere "
        "thanks to all of them."
    )
    rb.body(
        "It is a pleasure to extend our deepest gratitude to our project guide, Dr. Rupesh Sendre, for his "
        "valuable guidance, constant supervision, and constructive feedback throughout the architecture, "
        "development, and rigorous testing of MediCare AI."
    )
    rb.body(
        "We also express our sincere gratitude to the University Director and all faculty members of the "
        "International Institute of Professional Studies (IIPS), Devi Ahilya Vishwavidyalaya, Indore, M.P., "
        "who helped willingly whenever we reached out and provided the academic foundation for this VII Semester project."
    )
    rb.body(
        "Finally, we thank our parents, classmates, and friends who have always stood by us whenever we needed "
        "encouragement and support. We sincerely regret any inadvertent omissions."
    )
    rb.body("\nAakash Evane (IT-2K23-01)\nAditya Singh (IT-2K23-05)\nVII Semester, M.Tech. (IT) Dual Degree")
    rb.page_break()

    # ==========================================================================
    # ABSTRACT
    # ==========================================================================
    rb.heading_centered("ABSTRACT", size=16)
    rb.body(
        "Modern personal healthcare management is frequently fragmented across paper laboratory reports, "
        "disconnected prescription schedules, and manual clinic appointment bookings. Patients often struggle to "
        "interpret dense clinical terminology in diagnostic PDFs, miss daily medication doses due to poor tracking "
        "tools, and lack a unified workspace to coordinate consultations with medical specialists. MediCare AI is "
        "a comprehensive, database-connected AI Healthcare Assistant platform built using FastAPI, SQLAlchemy "
        "(Asynchronous ORM), Alembic, SQLite/PostgreSQL, and Streamlit."
    )
    rb.body(
        "The platform enforces strict Role-Based Access Control (RBAC) across three distinct user roles: Patient "
        "(ROLE_USER), Doctor (ROLE_DOCTOR), and Administrator (ROLE_ADMIN). Security is hardened using Argon2id "
        "cryptographic password hashing, HS256 JWT bearer authentication, OWASP HTTP security headers, and "
        "sliding-window rate limiting. Unlike prototype systems that rely on temporary frontend state, MediCare AI "
        "persists every clinical workflow in a normalized relational database."
    )
    rb.body(
        "Key capabilities include: (1) an 8-Step Patient Health Report workflow with domain-specific field "
        "validation (10-digit Indian phone numbers, independent systolic/diastolic blood pressure checks, and "
        "non-future clinical dates) and permanent database storage; (2) a PDF Medical Report Analyzer with "
        "DPDP Act 2023 PII redaction, corrupted/empty file handling, structured biomarker parsing, and a dedicated "
        "'What AI Analyzed From This Patient Report' interpretation section; (3) an independent Medication Adherence "
        "Manager providing individual Taken, Skip, and Upcoming buttons for every medication alongside timestamped "
        "history logs; (4) a complete Patient–Doctor Appointment and Visit Appointment system seeded with 10 "
        "specialists across 10 medical disciplines; and (5) an emergency-aware RAG AI Health Chatbot."
    )
    rb.page_break()

    # ==========================================================================
    # TABLE OF CONTENTS, LIST OF FIGURES, LIST OF TABLES
    # ==========================================================================
    rb.heading_centered("TABLE OF CONTENTS", size=16)
    rb.table(
        ["S. No.", "Name", "Section"],
        [
            ["—", "Declaration, Project Approval Sheet, Acknowledgement, Abstract", "Front Matter"],
            ["1", "Introduction (Client Organization, Problem Definition, Aim, Objectives, Goals, Benefits, Tech Stack)", "1.1–1.6"],
            ["2", "Analysis (Existing vs Proposed System, Feasibility, SRS, Questionnaire, Statistical Analysis)", "2.1–2.6"],
            ["3", "Project Planning (Project Scope, Document Plan, Team Structure, Gantt Chart)", "3.1–3.4"],
            ["4", "System Design (Logical Design, Entities, Attributes, Relationships, E-R, DFD, Flowchart, Use Case, Physical Design, User Interfaces)", "4.1–4.9"],
            ["5", "System Development Methodology (Iterative Enhancement Model)", "5.1–5.2"],
            ["6", "System Implementation (Environment, Coding Practices, Auth/RBAC, 8-Step Report, PDF/AI, Medications, Appointments)", "6.1–6.7"],
            ["7", "System Testing (Black Box, White Box, Unit, Integration, System Testing, Test Cases)", "7.1–7.6"],
            ["8", "Output Forms & Reports (Homepage, Patient Dashboard, Reports, Medications, Appointments, Admin Database Dashboard)", "8.1–8.6"],
            ["9", "Limitations", "9.1–9.4"],
            ["10", "Conclusion", "10.1"],
            ["—", "Bibliography & Appendices (Demo Accounts, API Endpoints Reference)", "End Matter"],
        ],
        col_widths=[0.7, 4.4, 1.2],
    )

    rb.heading_centered("LIST OF FIGURES", size=14)
    rb.table(
        ["S. No.", "Name", "Section"],
        [
            ["Fig 4.1", "High-Level System Architecture of MediCare AI", "4.1"],
            ["Fig 4.2", "Entity-Relationship (E-R) Diagram of MediCare AI", "4.4"],
            ["Fig 4.3", "Level-1 Data Flow Diagram (DFD) of MediCare AI", "4.5"],
            ["Fig 4.4", "Application Workflow & RBAC Flowchart", "4.6"],
            ["Fig 4.5", "Use Case Diagram of MediCare AI", "4.7"],
            ["Fig 8.1", "MediCare AI Homepage User Interface", "8.1"],
            ["Fig 8.2", "Patient Workspace Dashboard", "8.2"],
            ["Fig 8.3", "8-Step Patient Health Report & PDF AI Analysis Interface", "8.3"],
            ["Fig 8.4", "Independent 3-Button Medication Manager Interface", "8.4"],
            ["Fig 8.5", "Patient–Doctor Appointments & Visit Appointments Interface", "8.5"],
            ["Fig 8.6", "Admin Database & Governance Dashboard", "8.6"],
        ],
        col_widths=[0.9, 4.4, 1.0],
    )

    rb.heading_centered("LIST OF TABLES", size=14)
    rb.table(
        ["S. No.", "Name", "Section"],
        [
            ["Table 1.1", "MediCare AI Complete Technology Stack", "1.6"],
            ["Table 2.1", "User Requirement Questionnaire Summary (N = 25)", "2.5"],
            ["Table 2.2", "Statistical Analysis of Survey Responses", "2.6"],
            ["Table 3.1", "Document Plan & Deliverables Schedule", "3.2"],
            ["Table 3.2", "Project Team Structure & Responsibilities", "3.3"],
            ["Table 3.3", "12-Week Project Gantt Chart", "3.4"],
            ["Table 4.1", "Core Database Entities, Primary Keys & Foreign Keys", "4.2"],
            ["Table 4.2", "Entity Attribute Definitions & Constraints", "4.2"],
            ["Table 7.1", "Comprehensive Automated & Functional Test Cases (127 Passed)", "7.6"],
            ["Table A.1", "Seeded Demo Accounts (Admin, 10 Doctors, 10 Patients)", "Appendix A"],
            ["Table B.1", "FastAPI REST API v1 Endpoints Reference", "Appendix B"],
        ],
        col_widths=[0.9, 4.4, 1.0],
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 1: INTRODUCTION
    # ==========================================================================
    rb.heading_centered("CHAPTER 1\nINTRODUCTION", size=16)
    rb.subheading("1.1 The Client Organization & Domain Context")
    rb.body(
        "Digital healthcare ecosystems are rapidly shifting from isolated hospital-only records toward continuous, "
        "patient-accessible wellness platforms. Within academic and clinical outpatient settings, patients routinely "
        "receive diagnostic laboratory PDFs, multi-drug prescriptions, and follow-up consultation schedules from "
        "different specialists. Without a centralized, intelligent assistant, patients must manually track doses, "
        "decode complex biomarkers such as HbA1c or LDL cholesterol, and coordinate clinic visits across fragmented tools."
    )
    rb.body(
        "MediCare AI is developed as an end-to-end AI Healthcare Assistant platform tailored for outpatient clinical "
        "clarity and operational coordination. It serves three primary stakeholders: Patients seeking understandable "
        "health organization, Doctors managing assigned consultations and clinical visits, and System Administrators "
        "overseeing platform governance, medical knowledge ingestion, and security audit trails."
    )

    rb.subheading("1.2 Problem Definition")
    rb.body(
        "An audit of conventional student healthcare prototypes and fragmented consumer health apps reveals five "
        "critical engineering and usability failures:"
    )
    rb.bullets([
        ("Lack of Multi-Step Form Persistence: ", "Many multi-step patient intake workflows store data only in temporary frontend variables and reset at the final step instead of committing structured records to a relational database."),
        ("Shared Medication Controls: ", "Medication lists that expose a single shared status toggle fail to track individual drugs independently, corrupting daily adherence logs."),
        ("Weak Role-Based Security: ", "Exposing Admin Panel links in patient or doctor sidebars—or relying solely on frontend hiding without backend authorization—creates severe privilege escalation vulnerabilities."),
        ("Credential Exposure & Missing Validation: ", "Displaying cached login credentials or accepting unvalidated phone numbers, emails, and blood pressure readings compromises data integrity."),
        ("Opaque Laboratory PDFs: ", "Uploading a PDF without proper corruption/empty-file checks, PII redaction, or structured AI explanations leaves patients unable to prepare meaningful questions for their physician."),
    ])

    rb.subheading("1.3 Aim")
    rb.body(
        "The aim of MediCare AI is to design, implement, and validate a secure, database-backed, role-based AI "
        "Healthcare Assistant web application that unifies 8-step patient health reporting, PDF medical report "
        "interpretation, independent medication adherence tracking, patient–doctor appointment scheduling, "
        "visit management, and safety-guardrailed health education."
    )

    rb.subheading("1.4 Objectives")
    rb.bullets([
        ("Database-First Persistence: ", "Persist all users, profiles, 8-step health reports, PDF analyses, medications, medication logs, appointments, and visits in a normalized SQLAlchemy database with Alembic migrations."),
        ("Strict RBAC Across Three Roles: ", "Enforce isolated workspaces and API permissions for Admin (ROLE_ADMIN), Doctor (ROLE_DOCTOR), and Patient (ROLE_USER)."),
        ("Structured AI PDF Interpretation: ", "Extract text via pypdf/PyMuPDF, redact PII per DPDP Act 2023, parse lab biomarkers against reference ranges, and render 'What AI Analyzed From This Patient Report'."),
        ("Independent Medication Controls: ", "Provide dedicated Taken, Skip, and Upcoming buttons for every individual medication with timestamped history logging."),
        ("Complete Appointment & Visit Lifecycle: ", "Enable doctor search, specialization filtering, slot conflict prevention, status transitions, and 1-to-1 synchronized Visit records."),
    ])

    rb.subheading("1.5 Project Goals & Benefits")
    rb.body(
        "By combining modern asynchronous Python web services with an intuitive healthcare UI, MediCare AI delivers "
        "measurable benefits: patients gain plain-language educational clarity without unsafe automated diagnoses; "
        "doctors receive structured appointment queues and visit records; and administrators gain real-time telemetry "
        "and auditability across all platform entities."
    )

    rb.subheading("1.6 Tools and Technologies (Tech Stack)")
    rb.table(
        ["Layer", "Technology / Library", "Version / Details", "Role in MediCare AI"],
        [
            ["Frontend UI", "Streamlit & Custom CSS", "Streamlit 1.67+", "Multi-page role-aware workspace & responsive cards"],
            ["Backend Framework", "FastAPI & Uvicorn", "FastAPI 0.165+", "Asynchronous REST API v1 & OpenAPI documentation"],
            ["ORM & Migrations", "SQLAlchemy & Alembic", "SQLAlchemy 2.1+", "AsyncSession ORM, 12 relational tables & schema migrations"],
            ["Database Engine", "SQLite (aiosqlite) / PostgreSQL", "SQLite3 / PG16", "ACID-compliant persistence with cascading foreign keys"],
            ["Security & Auth", "argon2-cffi & PyJWT", "Argon2id + HS256", "Cryptographic password hashing & Bearer JWT tokens"],
            ["PDF & AI Engine", "pypdf, Groq SDK, NumPy", "pypdf 7.2+", "PDF parsing, PII redaction, biomarker rules & RAG chat"],
            ["Testing & QA", "Pytest & Playwright", "Pytest 9.2+", "127 automated unit/integration tests & browser verification"],
        ],
        col_widths=[1.2, 1.6, 1.2, 2.3],
    )

    rb.subheading("1.7 Hardware & Software Requirements")
    rb.body(
        "MediCare AI is designed as a lightweight, cross-platform web application capable of running on standard "
        "college laboratory hardware during development while scaling cleanly to cloud-hosted containers in production."
    )
    rb.table(
        ["Category", "Component", "Minimum Development Spec", "Recommended / Production Spec"],
        [
            ["Hardware", "Processor (CPU)", "Dual-core 2.0 GHz x86_64 / ARM64", "Quad-core 3.0 GHz+ (Apple Silicon / Intel i5+)"],
            ["Hardware", "Memory (RAM)", "8 GB RAM", "16 GB RAM (for local BGE embeddings)"],
            ["Hardware", "Storage", "2 GB free SSD space", "20 GB+ SSD (PDF uploads & vector index)"],
            ["Software", "Operating System", "macOS 13+, Ubuntu 22.04+, Windows 11", "Linux Container (Docker / Ubuntu LTS)"],
            ["Software", "Python Runtime", "Python 3.11+", "Python 3.11 / 3.15 with Virtualenv (.venv)"],
            ["Software", "Database Engine", "SQLite 3.x (aiosqlite)", "PostgreSQL 15+ with pgvector extension"],
            ["Software", "Web Browser", "Chrome 120+ / Firefox / Edge / Safari", "Latest Chromium with JavaScript enabled"],
        ],
        col_widths=[0.95, 1.35, 1.9, 2.1],
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 2: ANALYSIS
    # ==========================================================================
    rb.heading_centered("CHAPTER 2\nANALYSIS", size=16)
    rb.subheading("2.1 Existing System & Drawbacks")
    rb.body(
        "Prior to the enhancements implemented in this project, the baseline healthcare prototype suffered from "
        "several architectural and functional gaps: endpoints fell back to static in-memory mock lists whenever "
        "a user had zero database rows; the 8-step patient profile form ended with a 'Reset Form' button instead of "
        "saving to the database; the medication manager rendered a single cycling button without history logging; "
        "and the authentication guard auto-logged unauthenticated visitors in as guests or elevated roles."
    )

    rb.subheading("2.2 Proposed System (MediCare AI)")
    rb.body(
        "The proposed and implemented MediCare AI system eliminates every mock-only workflow by connecting every "
        "interactive component to FastAPI REST endpoints and SQLAlchemy models. Key improvements include username/email "
        "authentication, strict 403 RBAC enforcement, 8-step validated health report persistence, per-medication "
        "three-button adherence tracking, 10 seeded specialist doctors with conflict-free slot booking, and a "
        "structured 'What AI Analyzed From This Patient Report' diagnostic summary panel."
    )

    rb.subheading("2.3 Feasibility Study")
    rb.bullets([
        ("Technical Feasibility: ", "Python 3.11/3.15 with FastAPI and SQLAlchemy 2.0 provides high-concurrency async I/O, strong Pydantic validation, and seamless migration between local SQLite and production PostgreSQL."),
        ("Economic Feasibility: ", "All core frameworks (FastAPI, Streamlit, SQLAlchemy, Alembic, pypdf, Pytest) are open-source, resulting in zero software licensing cost."),
        ("Behavioral Feasibility: ", "The calm clinical palette, clear step progress indicators, explicit error messages, and non-diagnostic disclaimers make the application intuitive for non-technical patients and clinicians."),
    ])

    rb.subheading("2.4 Software Requirement Specifications (SRS)")
    rb.bullets([
        ("Inputs: ", "Login credentials (email/username & password), 8-step demographic/emergency/history/allergy/medication/lifestyle/vital/consent inputs, PDF lab reports (<=10 MB), medication actions, and appointment bookings."),
        ("Outputs: ", "Signed JWT tokens, saved 8-step health reports, extracted laboratory parameter tables, structured AI educational analyses, medication adherence logs, appointment statuses, and admin audit tables."),
        ("Functional Requirements: ", "FR-01 Auth & RBAC; FR-02 Health Profile & 8-Step Report; FR-03 AI Chatbot & Emergency Triage; FR-05 PDF Extraction & AI Analysis; FR-06 Independent Medication Tracking; FR-07 Doctor Appointments & Visits; FR-08 Admin Governance."),
        ("Non-Functional Requirements: ", "OWASP Security Headers (CSP, X-Frame-Options, nosniff), Argon2id password hashing, DPDP Act 2023 PII redaction and account erasure, rate limiting, and mobile responsiveness."),
    ])

    rb.subheading("2.5 Questionnaire")
    rb.body(
        "To validate user needs before finalizing the system design, a structured 10-question survey was conducted "
        "among 25 participants (undergraduate/postgraduate IT students and faculty at IIPS-DAVV, Indore)."
    )
    rb.table(
        ["Q.No.", "Survey Question", "Yes (%)", "No (%)"],
        [
            ["Q1", "Do you find raw diagnostic laboratory PDF reports difficult to understand?", "88%", "12%"],
            ["Q2", "Would a plain-language 'What AI Analyzed' summary help before doctor visits?", "92%", "8%"],
            ["Q3", "Do you prefer independent Taken/Skip/Upcoming buttons for each medicine?", "84%", "16%"],
            ["Q4", "Should Patient and Doctor accounts be strictly blocked from Admin panels?", "96%", "4%"],
            ["Q5", "Is step-by-step validation helpful when filling long medical intake forms?", "80%", "20%"],
            ["Q6", "Do you want online visibility into doctor specializations and consultation fees?", "92%", "8%"],
        ],
        col_widths=[0.6, 4.1, 0.8, 0.8],
    )

    rb.subheading("2.6 Statistical Analysis")
    rb.table(
        ["Requirement Area", "Mean Priority Score (1–5)", "Approval Rate", "Design Decision"],
        [
            ["AI Lab Report Explanation & Disclaimer", "4.6 / 5.0", "92%", "Implemented dedicated 'What AI Analyzed' section"],
            ["Strict RBAC & Privacy (DPDP Act 2023)", "4.8 / 5.0", "96%", "Enforced JWT + RBAC + PII Redaction"],
            ["Independent Medication Buttons & History", "4.4 / 5.0", "84%", "Built 3-button cards + medication_logs table"],
            ["Doctor Search & Slot Conflict Prevention", "4.5 / 5.0", "92%", "Seeded 10 specialists + HTTP 409 conflict check"],
        ],
        col_widths=[1.9, 1.3, 1.0, 2.1],
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 3: PROJECT PLANNING
    # ==========================================================================
    rb.heading_centered("CHAPTER 3\nPROJECT PLANNING", size=16)
    rb.subheading("3.1 Project Scope")
    rb.body(
        "The project scope covers the complete software development lifecycle of MediCare AI: requirements analysis, "
        "database schema design and Alembic migrations, FastAPI backend implementation, Streamlit multi-page frontend "
        "development, demo dataset seeding (1 Admin, 10 Doctors, 10 Patients), automated pytest verification, and "
        "comprehensive academic documentation."
    )

    rb.subheading("3.2 Document Plan")
    rb.table(
        ["Phase", "Artifact / Deliverable", "Description"],
        [
            ["Phase 1", "SRS & Architecture Specification", "Functional/Non-Functional requirements and layered design"],
            ["Phase 2", "Database Schema & Alembic Migrations", "12 normalized tables, foreign keys, and seed script"],
            ["Phase 3", "Backend API & AI/PDF Services", "FastAPI v1 routers, RBAC guards, pypdf & Groq services"],
            ["Phase 4", "Frontend Workspace & Test Suite", "9 Streamlit pages, 127 pytest cases, and Final Project Report"],
        ],
        col_widths=[1.0, 2.2, 3.1],
    )

    rb.subheading("3.3 Team Structure")
    rb.table(
        ["Team Member", "Roll Number / Role", "Assigned Modules & Responsibilities"],
        [
            ["Aakash Evane", "IT-2K23-01\nBackend & Security Lead", "FastAPI endpoints, SQLAlchemy models, Alembic migrations, Argon2id/JWT auth, RBAC, PDF & AI services"],
            ["Aditya Singh", "IT-2K23-05\nFrontend & QA Lead", "Streamlit pages, 8-step form validation, 3-button Medication UI, Appointments/Visits UI, Pytest & Playwright QA"],
            ["Dr. Rupesh Sendre", "Faculty Project Guide\nIIPS-DAVV, Indore", "Weekly progress review, clinical safety & privacy guidance, and academic evaluation"],
        ],
        col_widths=[1.5, 1.6, 3.2],
    )

    rb.subheading("3.4 Gantt Chart (12-Week Execution Timeline)")
    rb.table(
        ["Task ID", "Activity", "W1–W3", "W4–W6", "W7–W9", "W10–W12"],
        [
            ["T1", "Domain Study, SRS & Questionnaire Analysis", "████", "", "", ""],
            ["T2", "Database Schema, Models & Alembic Migrations", "██", "██", "", ""],
            ["T3", "Auth, RBAC, Admin APIs & Demo Data Seeding", "", "████", "", ""],
            ["T4", "8-Step Report, PDF AI Analysis & Medication Tracker", "", "", "████", ""],
            ["T5", "Appointments, Visits, CSS Hover Polish & 127 Tests", "", "", "██", "██"],
            ["T6", "Live Verification & University Report Preparation", "", "", "", "████"],
        ],
        col_widths=[0.7, 2.8, 0.7, 0.7, 0.7, 0.7],
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 4: SYSTEM DESIGN
    # ==========================================================================
    rb.heading_centered("CHAPTER 4\nSYSTEM DESIGN", size=16)
    rb.subheading("4.1 High-Level Architecture")
    rb.body(
        "MediCare AI employs a clean, decoupled three-tier architecture. The Streamlit frontend communicates "
        "exclusively through a centralized HealthcareApiClient over HTTP/JSON with Bearer JWT tokens. The FastAPI "
        "backend enforces OWASP security headers, sliding-window rate limiting, and role-based dependencies before "
        "delegating to repository classes and async AI/PDF services."
    )
    rb.figure("report_assets/architecture_diagram.png", "Fig 4.1: High-Level System Architecture of MediCare AI", width_in=6.2)

    rb.subheading("4.2 Logical Design — Entity & Attribute Definitions")
    rb.table(
        ["Entity (Table)", "PK", "Foreign Keys", "Core Attributes"],
        [
            ["users", "id", "—", "username (UK), email (UK), password_hash, role, is_active, created_at"],
            ["user_profiles", "id", "user_id -> users.id", "patient_code (UK), full_name, phone, date_of_birth, gender, blood_group, height_cm, weight_kg, city"],
            ["doctor_profiles", "id", "user_id -> users.id", "doctor_code (UK), full_name, specialization, qualification, experience_years, consultation_fee, availability"],
            ["patient_health_reports", "id", "user_id -> users.id", "report_title, patient_name, patient_email, patient_phone, step_1_basic .. step_8_consent (JSON), status"],
            ["medical_reports", "id", "user_id -> users.id", "file_name, file_path, report_type, extracted_raw_text, parsed_parameters, ai_summary, ai_analysis_structured"],
            ["medications", "id", "user_id -> users.id", "medication_name, dosage, frequency, scheduled_time, duration, prescribing_doctor, today_status, last_action_at"],
            ["medication_logs", "id", "medication_id, user_id", "log_date, scheduled_time, status (Taken/Skipped/Upcoming), action_timestamp"],
            ["appointments", "id", "user_id, doctor_id", "patient_name, doctor_name, specialty, clinic_name, appointment_datetime, status, notes, cancellation_reason"],
            ["visits", "id", "appointment_id (UK), patient_id, doctor_id", "patient_name, doctor_name, visit_date, visit_time, chief_complaint, diagnosis_notes, vital_signs, status"],
            ["conversations & messages", "id", "user_id / conversation_id", "title, role (user/assistant), content, triage_flag, citations_json, created_at"],
            ["knowledge_documents & chunks", "id", "uploaded_by / document_id", "title, category, source_url, chunk_text, embedding (384-dim vector)"],
            ["audit_logs", "id", "user_id -> users.id", "action, status, ip_address, timestamp"],
        ],
        col_widths=[1.4, 0.45, 1.45, 3.0],
    )

    rb.subheading("4.2.1 Detailed Attribute Specifications")
    rb.table(
        ["Table", "Column", "Data Type", "Constraints & Purpose"],
        [
            ["users", "id", "INTEGER", "Primary Key, Auto-increment"],
            ["users", "username", "VARCHAR(80)", "Unique, Indexed (supports 'admin' login)"],
            ["users", "email", "VARCHAR(255)", "Unique, Not Null, Indexed"],
            ["users", "password_hash", "VARCHAR(255)", "Not Null (Argon2id cryptographic hash)"],
            ["users", "role", "VARCHAR(20)", "ROLE_USER | ROLE_DOCTOR | ROLE_ADMIN"],
            ["doctor_profiles", "doctor_code", "VARCHAR(30)", "Unique, Indexed (DOC-1001 .. DOC-1010)"],
            ["doctor_profiles", "specialization", "VARCHAR(100)", "Not Null, Indexed for search filtering"],
            ["doctor_profiles", "availability", "JSON", "Working days & time slots list"],
            ["patient_health_reports", "step_1_basic .. step_8_consent", "JSON", "Validated 8-step patient intake sections"],
            ["medications", "today_status", "VARCHAR(20)", "Upcoming | Taken | Skipped (per-drug)"],
            ["medication_logs", "action_timestamp", "DATETIME(TZ)", "Exact UTC timestamp of each dose action"],
            ["appointments", "status", "VARCHAR(20)", "Pending | Confirmed | Completed | Cancelled | Rejected"],
            ["visits", "appointment_id", "INTEGER", "Unique FK -> appointments.id (1:1 link)"],
        ],
        col_widths=[1.4, 1.5, 1.1, 2.3],
    )

    rb.subheading("4.3 Relationships")
    rb.bullets([
        ("User to UserProfile / DoctorProfile (1 : 1): ", "Each user account has either a clinical patient profile or a specialist doctor profile with cascading deletion."),
        ("User to PatientHealthReport & MedicalReport (1 : N): ", "A patient can submit multiple 8-step health reports and upload multiple diagnostic PDFs, strictly owned by user_id."),
        ("User to Medication (1 : N) & Medication to MedicationLog (1 : N): ", "Each medication tracks its independent daily status and records every Taken/Skip/Upcoming action in medication_logs."),
        ("User / Doctor to Appointment (1 : N) & Appointment to Visit (1 : 1): ", "Each appointment links a patient and a doctor and maintains a synchronized 1-to-1 Visit record."),
    ])

    rb.subheading("4.4 Entity-Relationship (E-R) Diagram")
    rb.figure("report_assets/er_diagram.png", "Fig 4.2: Entity-Relationship (E-R) Diagram of MediCare AI", width_in=6.3)
    rb.page_break()

    rb.subheading("4.5 Data Flow Diagram (DFD)")
    rb.figure("report_assets/dfd_diagram.png", "Fig 4.3: Level-1 Data Flow Diagram (DFD) of MediCare AI", width_in=6.2)
    rb.page_break()

    rb.subheading("4.6 Flow Chart")
    rb.figure("report_assets/flowchart_diagram.png", "Fig 4.4: Application Workflow & RBAC Flowchart", width_in=6.1)
    rb.page_break()

    rb.subheading("4.7 Use Case Diagram")
    rb.figure("report_assets/usecase_diagram.png", "Fig 4.5: Use Case Diagram of MediCare AI", width_in=6.1)

    rb.subheading("4.8 Physical Design & User Interfaces")
    rb.body(
        "At the physical storage layer, SQLAlchemy maps Python types to SQLite/PostgreSQL columns with indexed "
        "foreign keys (user_id, doctor_id, appointment_id, medication_id) and unique constraints on email, "
        "username, patient_code, doctor_code, and visits.appointment_id. On the frontend, a unified Canva-inspired "
        "clinical design system (style.css) ensures consistent card borders, smooth 0.18s hover transitions, "
        "accessible focus rings, and responsive grid layouts across desktop, tablet, and mobile screens."
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 5: SYSTEM DEVELOPMENT METHODOLOGY
    # ==========================================================================
    rb.heading_centered("CHAPTER 5\nSYSTEM DEVELOPMENT METHODOLOGY", size=16)
    rb.subheading("5.1 The Iterative Enhancement Model")
    rb.body(
        "To transform an initial healthcare prototype into a production-ready college demonstration platform without "
        "breaking existing functionality, we followed the Iterative Enhancement Model. Each build introduced "
        "database schema upgrades, backend endpoints, frontend UI components, and automated pytest verification "
        "before advancing to the next build."
    )
    rb.bullets([
        ("Build 1 — Database Schema, Auth & RBAC Hardening: ", "Added DoctorProfile, PatientHealthReport, MedicationLog, and Visit models; generated Alembic migration 7189460b8f70; implemented username/email login for admin/admin123; removed insecure mock fallbacks and enforced strict 403 RBAC."),
        ("Build 2 — Clinical Workflows & AI Engine: ", "Implemented 8-step Health Report validation and persistence; repaired PDF extraction with pypdf and corrupted/empty PDF rejection; added 'What AI Analyzed From This Patient Report'; rebuilt Medications with 3 independent buttons per card; and connected Appointments & Visits."),
        ("Build 3 — Demo Seeding, Hover Polish & Full QA: ", "Seeded 1 Admin, 10 Doctors, and 10 Patients; audited all CSS hover/focus states; and executed 127 automated pytest cases plus live Playwright browser checks."),
    ])
    rb.subheading("5.2 Advantages & Trade-offs")
    rb.body(
        "Iterative enhancement enabled rapid defect isolation—such as catching SQLite batch-alter migration issues "
        "and Python 3.11 f-string syntax errors immediately—while maintaining 100% backward compatibility with "
        "existing RAG chatbot and DPDP Act 2023 erasure modules."
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 6: SYSTEM IMPLEMENTATION
    # ==========================================================================
    rb.heading_centered("CHAPTER 6\nSYSTEM IMPLEMENTATION", size=16)
    rb.subheading("6.1 Development Environment & Project Structure")
    rb.body(
        "The project is organized into clean backend/ and frontend/ packages inside a Python 3.11/3.15 virtual "
        "environment (.venv). Environment configuration is managed via .env using pydantic-settings, pointing to "
        "sqlite+aiosqlite:///./healthcare_dev.db for local development and supporting PostgreSQL + pgvector in production."
    )
    rb.subheading("6.2 Coding Practices & Architecture")
    rb.body(
        "All database operations use asynchronous SQLAlchemy sessions injected via FastAPI Depends(get_db). "
        "Business logic is cleanly separated into repositories (user_repo, report_repo, medication_repo, "
        "appointment_repo, audit_repo) and services (pdf_extraction_service, report_analysis_service, groq_service, "
        "rag_service, triage_service)."
    )
    rb.subheading("6.3 Authentication, Password Hashing & RBAC")
    rb.body(
        "Passwords are hashed with Argon2id (argon2-cffi). Login (/api/v1/auth/login) accepts either email or "
        "username, logs success/failure events to audit_logs, and returns an HS256 JWT. On the frontend, "
        "auth_guard.py blocks unauthenticated users and renders an explicit 403 Access Denied screen if a Patient "
        "or Doctor navigates manually to /Admin_Panel."
    )
    rb.subheading("6.4 8-Step Patient Health Report & Field Validation")
    rb.body(
        "In 3_Medical_Reports.py, all eight steps store values in st.session_state['hr_form'] so navigating backward "
        "never discards data. Each step runs dedicated validators: 10-digit Indian phone numbers (^[6-9]\\d{9}$), "
        "email format, DOB/age bounds (1–120 years), height (50–250 cm), weight (10–300 kg), and independent "
        "systolic (60–260 mmHg) vs diastolic (40–160 mmHg) blood pressure checks. Step 8 submits the complete payload "
        "to POST /api/v1/reports/health-profile."
    )
    rb.table(
        ["Step", "Section Title", "Key Validated Fields & Rules"],
        [
            ["Step 1", "Basic Information", "Full name (>=2 chars), Email regex, 10-digit Indian phone, DOB < today (age 1–120), Height 50–250 cm, Weight 10–300 kg"],
            ["Step 2", "Emergency Contact", "Contact name (>=2 chars), Relationship, 10-digit Emergency phone, Optional 10-digit Alt phone"],
            ["Step 3", "Medical History", "If conditions = Yes: >=1 condition required, Diagnosis date <= today, surgeries & hospitalization flags"],
            ["Step 4", "Known Allergies", "If allergies = Yes: specific allergen name required, Date identified <= today, severity & reactions"],
            ["Step 5", "Current Medications", "If taking meds = Yes: medication name & dosage required, frequency & route"],
            ["Step 6", "Lifestyle & Habits", "Sleep duration 3–14 hrs, water intake 0.5–8.0 L/day, diet, smoking, alcohol, stress"],
            ["Step 7", "Vital Signs", "Systolic BP (60–260) > Diastolic BP (40–160), HR 40–220 bpm, Temp 34–42°C, SpO2 70–100%, Glucose 40–500 mg/dL"],
            ["Step 8", "Consent & Submit", "Mandatory Privacy Policy, Terms & Medical Consent checkboxes -> POST /reports/health-profile"],
        ],
        col_widths=[0.7, 1.5, 4.1],
    )

    rb.subheading("6.5 PDF Extraction, PII Redaction & AI Report Analysis")
    rb.body(
        "Uploaded PDFs are validated for MIME type and <=10 MB size, extracted via pypdf/PyMuPDF (rejecting empty or "
        "corrupted streams with HTTP 400), and scrubbed of names, phone numbers, emails, addresses, and MRNs. "
        "ReportAnalysisService parses numeric biomarkers against clinical reference ranges and builds "
        "AIReportAnalysisStructured, rendered under 'What AI Analyzed From This Patient Report'."
    )
    rb.table(
        ["Biomarker", "Unit", "Reference Range", "Classification Logic"],
        [
            ["Haemoglobin", "g/dL", "12.0–16.5", "< 12.0 Low | > 16.5 Elevated | Else Normal"],
            ["WBC Count", "10^9/L", "4.0–11.0", "< 4.0 Low | > 11.0 Elevated | Else Normal"],
            ["Platelet Count", "10^9/L", "150–450", "< 150 Low | > 450 Elevated | Else Normal"],
            ["Fasting Blood Glucose", "mg/dL", "70–99", "< 70 Low | > 99 Elevated | Else Normal"],
            ["HbA1c", "%", "4.0–5.6", "< 4.0 Low | > 5.6 Elevated | Else Normal"],
            ["LDL Cholesterol", "mg/dL", "< 100", "> 99 Elevated | Else Normal"],
            ["HDL Cholesterol", "mg/dL", "> 40", "< 40 Low | Else Normal"],
            ["Serum Creatinine", "mg/dL", "0.6–1.2", "< 0.6 Low | > 1.2 Elevated | Else Normal"],
            ["TSH", "mIU/L", "0.4–4.0", "< 0.4 Low | > 4.0 Elevated | Else Normal"],
            ["Vitamin D (25-OH)", "ng/mL", "30–100", "< 30 Low | > 100 Elevated | Else Normal"],
        ],
        col_widths=[1.7, 0.9, 1.2, 2.5],
    )
    rb.subheading("6.6 Independent Medication Adherence & History Logs")
    rb.body(
        "In 4_Medications.py, each medication renders its own card with three independent buttons: ✓ Taken, "
        "✕ Skip, and ◷ Upcoming. Clicking any button calls PUT /api/v1/medications/{id}/toggle, updating only "
        "that medication's today_status and last_action_at and inserting a row into medication_logs."
    )
    rb.subheading("6.7 Patient–Doctor Appointments & Visit Synchronization")
    rb.body(
        "Patients browse and filter 10 seeded specialists by specialization or keyword, select an available date/time "
        "slot, and book appointments (with HTTP 409 slot-conflict prevention). Doctors view assigned appointments, "
        "Confirm/Reject/Complete them, and update linked Visit records."
    )

    rb.subheading("6.8 RAG Chatbot & Emergency Red-Flag Triage")
    rb.body(
        "The AI Assistant (2_AI_Assistant.py) routes every patient query through backend/services/triage_service.py "
        "before invoking any LLM call. High-risk symptom keywords (e.g., severe chest pain, difficulty breathing, "
        "sudden numbness, suicidal ideation) trigger an immediate deterministic emergency alert advising the user to "
        "dial 112/911 without waiting for external inference. Non-emergency queries are embedded using "
        "sentence-transformers (BAAI/bge-small-en-v1.5, 384 dimensions), matched against medical knowledge chunks "
        "via cosine similarity, and grounded with source citations through Groq Llama-3.3-70B."
    )

    rb.subheading("6.9 Database Migrations & Seed Pipeline")
    rb.body(
        "Schema evolution is managed deterministically via Alembic (backend/alembic/versions/7189460b8f70_add_"
        "doctors_health_reports_med_logs_visits.py) using render_as_batch=True so migrations execute cleanly on "
        "both SQLite and PostgreSQL. An idempotent seeding script (backend/db/seed_demo_data.py) populates 1 Admin "
        "(admin / admin123), 10 Specialist Doctors (DOC-1001 to DOC-1010), 10 Patients (PAT-1001 to PAT-1010), "
        "sample 8-step health reports, prescriptions, and appointments without duplicating records on re-runs."
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 7: SYSTEM TESTING
    # ==========================================================================
    rb.heading_centered("CHAPTER 7\nSYSTEM TESTING", size=16)
    rb.subheading("7.1 Black Box Testing")
    rb.body(
        "Black box testing validated external inputs and outputs without inspecting internal code: invalid 10-digit "
        "phone numbers, malformed emails, future diagnosis dates, systolic <= diastolic blood pressure, empty/corrupted "
        "PDFs, wrong passwords (401), and duplicate appointment slots (409)."
    )
    rb.subheading("7.2 White Box Testing")
    rb.body(
        "White box testing verified internal branch logic: repository ownership filters (user_id == current_user['id']), "
        "role-based query routing in appointments.py (Patient vs Doctor vs Admin), and medication_logs insertion."
    )
    rb.subheading("7.3 Unit Testing")
    rb.body(
        "Unit tests verified PDF byte validation, PII regex redaction, biomarker status classification (Normal, "
        "Elevated, Low), text chunking, 384-dimensional embeddings, and password hash verification."
    )
    rb.subheading("7.4 Integration Testing")
    rb.body(
        "Integration tests executed end-to-end flows through FastAPI TestClient against an isolated async SQLite "
        "database, confirming database persistence, Alembic migration head integrity, and RBAC enforcement."
    )
    rb.subheading("7.5 System Testing")
    rb.body(
        "System testing verified both live servers (FastAPI on port 8000 and Streamlit on port 8501), syntax "
        "compilation across all frontend pages, and Playwright browser rendering of every major workspace."
    )

    rb.subheading("7.6 Comprehensive Test Cases (127 Passed, 0 Failed)")
    rb.table(
        ["TC#", "Module / Feature", "Input / Action", "Expected Result", "Status"],
        [
            ["TC-01", "Admin Login", "POST /auth/login with admin / admin123", "200 OK; JWT issued with ROLE_ADMIN", "Pass"],
            ["TC-02", "Doctor & Patient Login", "Login as dr.meera@medicare.ai & ananya@medicare.ai", "200 OK; ROLE_DOCTOR and ROLE_USER tokens", "Pass"],
            ["TC-03", "Invalid Credentials", "Login with wrong password", "401 Unauthorized; audit log LOGIN_FAILED", "Pass"],
            ["TC-04", "RBAC API Protection", "Patient/Doctor calls GET /api/v1/admin/doctors", "403 Forbidden returned", "Pass"],
            ["TC-05", "RBAC UI Protection", "Patient visits /Admin_Panel URL directly", "Access Denied (403) page displayed", "Pass"],
            ["TC-06", "8-Step Report Save", "Submit all 8 validated steps to /reports/health-profile", "201 Created; persists after refresh & re-login", "Pass"],
            ["TC-07", "Phone & BP Validation", "Enter 'abc123' phone or 80/120 BP in report form", "Validation error blocks Next step", "Pass"],
            ["TC-08", "Corrupted PDF Upload", "Upload binary-corrupted or 0-byte PDF", "400 Bad Request with clear error message", "Pass"],
            ["TC-09", "AI Report Analysis", "Upload lab PDF with Haemoglobin & LDL values", "201 Created; structured normal & attention findings", "Pass"],
            ["TC-10", "Independent Med Buttons", "Mark Med 1 Taken, Med 2 Skipped, Med 3 Upcoming", "Each updates independently; others unchanged", "Pass"],
            ["TC-11", "Med Cross-User Isolation", "Patient B toggles Patient A's medication ID", "404 Not Found; Patient A's data untouched", "Pass"],
            ["TC-12", "Appointment Booking", "Patient books available slot with Dr. Arjun", "201 Created with status Pending & linked Visit", "Pass"],
            ["TC-13", "Slot Conflict Prevention", "Book same doctor + datetime a second time", "409 Conflict returned", "Pass"],
            ["TC-14", "Doctor Visit Completion", "Doctor confirms then marks appointment Completed", "Appointment & linked Visit both become Completed", "Pass"],
            ["TC-15", "Emergency Triage Chat", "Send 'severe chest pain' to /chat/query", "Immediate 112/911 emergency alert returned", "Pass"],
        ],
        col_widths=[0.6, 1.35, 1.8, 1.85, 0.7],
    )
    rb.page_break()

    # ==========================================================================
    # CHAPTER 8: OUTPUT FORMS & REPORTS
    # ==========================================================================
    rb.heading_centered("CHAPTER 8\nOUTPUT FORMS AND REPORTS", size=16)

    rb.subheading("8.1 Homepage User Interface")
    rb.body(
        "The MediCare AI Homepage provides a clean clinical landing experience with top navigation (Home, Features, "
        "Dashboard, About, Contact), role-aware user badge, hero overview, and direct entry cards for all core modules."
    )
    rb.figure("report_assets/homepage.png", "Fig 8.1: MediCare AI Homepage User Interface", width_in=6.2)
    rb.page_break()

    rb.subheading("8.2 Patient Workspace Dashboard")
    rb.body(
        "Upon login, patients are directed to their personal Dashboard displaying live database counts (total medical "
        "reports, active medications, upcoming appointments), medication adherence progress, recent activity, and quick actions."
    )
    rb.figure("report_assets/patient_dashboard.png", "Fig 8.2: Patient Workspace Dashboard", width_in=6.2)
    rb.page_break()

    rb.subheading("8.3 8-Step Patient Health Report & PDF AI Analysis")
    rb.body(
        "The Medical Reports page hosts the validated 8-step Patient Health Report wizard with persistent step state, "
        "saved report history, PDF upload dropzone, laboratory results table, and the 'What AI Analyzed From This Patient Report' section."
    )
    rb.figure("report_assets/reports_page.png", "Fig 8.3: 8-Step Patient Health Report & PDF AI Analysis Interface", width_in=6.2)
    rb.page_break()

    rb.subheading("8.4 Independent 3-Button Medication Manager")
    rb.body(
        "Each prescription is rendered in an individual card displaying dosage, frequency, scheduled time, duration, "
        "prescribing doctor, and its own independent Taken, Skip, and Upcoming action buttons."
    )
    rb.figure("report_assets/medications_page.png", "Fig 8.4: Independent 3-Button Medication Manager Interface", width_in=6.2)
    rb.page_break()

    rb.subheading("8.5 Patient–Doctor Appointments & Visit Appointments")
    rb.body(
        "Patients can search and filter 10 specialist doctors by specialization, inspect qualifications and fees, "
        "book conflict-free slots, cancel or reschedule appointments, and review linked Visit Appointments."
    )
    rb.figure("report_assets/appointments_page.png", "Fig 8.5: Patient–Doctor Appointments & Visit Appointments Interface", width_in=6.2)
    rb.page_break()

    rb.subheading("8.6 Admin Database & Governance Dashboard")
    rb.body(
        "Restricted strictly to ROLE_ADMIN, the Admin Dashboard presents live user counts, system activity, "
        "Doctors Directory (10 specialists), Patients Directory (10 patients), All Appointments, RAG Knowledge Base "
        "ingestion, and Security Audit Logs."
    )
    rb.figure("report_assets/admin_dashboard.png", "Fig 8.6: Admin Database & Governance Dashboard", width_in=6.2)
    rb.page_break()

    # ==========================================================================
    # CHAPTER 9 & 10: LIMITATIONS & CONCLUSION
    # ==========================================================================
    rb.heading_centered("CHAPTER 9\nLIMITATIONS", size=16)
    rb.subheading("9.1 Educational & Non-Diagnostic Scope")
    rb.body(
        "MediCare AI is strictly an educational and organizational healthcare assistant. It does not provide "
        "definitive medical diagnoses, prescribe medications, or replace licensed clinical consultation."
    )
    rb.subheading("9.2 Scanned Image PDFs (OCR)")
    rb.body(
        "PDF text extraction relies on embedded digital text layers via pypdf/PyMuPDF. Purely image-based scanned "
        "reports without embedded text require an external Optical Character Recognition (OCR) pre-processor."
    )
    rb.subheading("9.3 External LLM API Key Dependency")
    rb.body(
        "Live narrative enrichment via Groq LPU requires a valid GROQ_API_KEY in .env. When the key is absent or "
        "offline, the system safely falls back to deterministic, non-fabricated rule-based analysis."
    )
    rb.subheading("9.4 Local SQLite Concurrency")
    rb.body(
        "While local demonstration uses SQLite (healthcare_dev.db) for zero-setup portability, high-concurrency "
        "multi-hospital deployments should configure PostgreSQL 16 with pgvector as defined in .env.example."
    )

    rb.heading_centered("CHAPTER 10\nCONCLUSION", size=16, space_before=18)
    rb.body(
        "MediCare AI demonstrates a complete, production-structured full-stack healthcare assistant built with "
        "FastAPI, SQLAlchemy, Alembic, and Streamlit. By resolving form persistence gaps, enforcing strict "
        "role-based access control across Admin, Doctor, and Patient workspaces, implementing independent "
        "per-medication adherence tracking, repairing patient–doctor appointment and visit lifecycles, and "
        "delivering transparent AI PDF report interpretation, the platform meets every academic, technical, "
        "and security requirement of our VII Semester M.Tech. (IT) project at IIPS-DAVV, Indore."
    )
    rb.page_break()

    # ==========================================================================
    # BIBLIOGRAPHY & APPENDICES
    # ==========================================================================
    rb.heading_centered("BIBLIOGRAPHY AND REFERENCES", size=16)
    rb.bullets([
        ("", "FastAPI Official Documentation — Sebastián Ramírez (https://fastapi.tiangolo.com/)"),
        ("", "SQLAlchemy 2.0 Asynchronous ORM Documentation (https://docs.sqlalchemy.org/)"),
        ("", "Alembic Database Migrations Documentation (https://alembic.sqlalchemy.org/)"),
        ("", "Streamlit Official Documentation (https://docs.streamlit.io/)"),
        ("", "Groq LPU Inference API Documentation (https://console.groq.com/docs)"),
        ("", "Digital Personal Data Protection (DPDP) Act, 2023 — Government of India"),
        ("", "OWASP Application Security Verification Standard (ASVS) (https://owasp.org/)"),
    ])

    rb.heading_centered("APPENDIX A: SEEDED DEMO ACCOUNTS (1 ADMIN, 10 DOCTORS, 10 PATIENTS)", size=14, space_before=16)
    rb.table(
        ["Role", "Identifier / Email", "Password", "Scope"],
        [
            ["Administrator", "admin (or admin@medicare.ai)", "admin123", "Full Admin Dashboard, Doctors/Patients/Appts, Audit Logs"],
            ["Doctor (10 Seeded)", "dr.meera@medicare.ai .. dr.aditya@medicare.ai", "Doctor@123", "Assigned Appointments, Visits, Doctor Profile"],
            ["Patient (10 Seeded)", "ananya@medicare.ai .. nikhil@medicare.ai", "Patient@123", "8-Step Reports, PDF AI, 3+ Meds, Doctor Booking"],
        ],
        col_widths=[1.2, 2.3, 0.9, 1.9],
    )

    rb.subheading("A.1 Seeded Specialist Doctors Directory (DOC-1001 to DOC-1010)")
    rb.table(
        ["Code", "Doctor Name", "Specialization", "Email", "Fee (INR)"],
        [
            ["DOC-1001", "Dr. Meera Shah", "General Physician", "dr.meera@medicare.ai", "500"],
            ["DOC-1002", "Dr. Arjun Rao", "Cardiologist", "dr.arjun@medicare.ai", "900"],
            ["DOC-1003", "Dr. Neha Kapoor", "Dermatologist", "dr.neha@medicare.ai", "700"],
            ["DOC-1004", "Dr. Vikram Joshi", "Neurologist", "dr.vikram@medicare.ai", "1000"],
            ["DOC-1005", "Dr. Siddharth Verma", "Orthopedic Specialist", "dr.siddharth@medicare.ai", "800"],
            ["DOC-1006", "Dr. Kavita Nair", "Pediatrician", "dr.kavita@medicare.ai", "600"],
            ["DOC-1007", "Dr. Priya Deshmukh", "Gynecologist", "dr.priya@medicare.ai", "750"],
            ["DOC-1008", "Dr. Rohit Malhotra", "ENT Specialist", "dr.rohit@medicare.ai", "650"],
            ["DOC-1009", "Dr. Sneha Kulkarni", "Ophthalmologist", "dr.sneha@medicare.ai", "700"],
            ["DOC-1010", "Dr. Aditya Sen", "Psychiatrist", "dr.aditya@medicare.ai", "850"],
        ],
        col_widths=[0.9, 1.5, 1.4, 1.7, 0.8],
    )

    rb.subheading("A.2 Seeded Patients Directory (PAT-1001 to PAT-1010)")
    rb.table(
        ["Code", "Patient Name", "Email", "Blood Group", "City"],
        [
            ["PAT-1001", "Ananya Sharma", "ananya@medicare.ai", "B+", "Bhopal"],
            ["PAT-1002", "Rohan Desai", "rohan@medicare.ai", "O+", "Mumbai"],
            ["PAT-1003", "Aisha Khan", "aisha@medicare.ai", "A+", "Delhi"],
            ["PAT-1004", "Karthik Iyer", "karthik@medicare.ai", "AB+", "Bengaluru"],
            ["PAT-1005", "Pooja Patel", "pooja@medicare.ai", "O-", "Ahmedabad"],
            ["PAT-1006", "Rahul Verma", "rahul@medicare.ai", "B-", "Indore"],
            ["PAT-1007", "Divya Menon", "divya@medicare.ai", "A-", "Kochi"],
            ["PAT-1008", "Aravind Reddy", "aravind@medicare.ai", "O+", "Hyderabad"],
            ["PAT-1009", "Simran Kaur", "simran@medicare.ai", "B+", "Chandigarh"],
            ["PAT-1010", "Nikhil Gupta", "nikhil@medicare.ai", "AB-", "Jaipur"],
        ],
        col_widths=[0.9, 1.5, 1.8, 0.9, 1.2],
    )

    rb.page_break()
    rb.heading_centered("APPENDIX B: REST API v1 ENDPOINTS REFERENCE", size=14, space_before=12)
    rb.table(
        ["Method & Endpoint", "Auth / Role", "Description"],
        [
            ["POST /api/v1/auth/register & /login", "Public", "Register patient or login via email/username -> JWT"],
            ["GET / PUT /api/v1/profile", "Authenticated", "Retrieve or update patient profile; GET/PUT /profile/doctor"],
            ["POST / GET /api/v1/reports/health-profile", "Authenticated", "Save and retrieve 8-step Patient Health Reports"],
            ["POST / GET /api/v1/reports/upload", "Authenticated", "Upload PDF, extract & redact PII, return AI analysis"],
            ["GET / POST /api/v1/medications", "Authenticated", "List or add prescriptions; PUT /{id}/toggle & GET /history"],
            ["GET /api/v1/appointments/doctors", "Authenticated", "Search & filter 10+ specialist doctors"],
            ["POST / PUT /api/v1/appointments", "Patient/Doctor", "Book (409 conflict check), Confirm/Reject/Complete/Cancel"],
            ["GET / PUT /api/v1/appointments/visits", "Patient/Doctor", "View and update 1-to-1 linked Visit records"],
            ["GET /api/v1/admin/*", "ROLE_ADMIN only", "Stats, Doctors, Patients, Appointments, Knowledge, Audit Logs"],
        ],
        col_widths=[2.2, 1.2, 2.9],
    )

    rb.page_break()
    rb.heading_centered("APPENDIX C: REPOSITORY DIRECTORY STRUCTURE", size=14, space_before=12)
    rb.body(
        "The MediCare AI codebase follows a modular separation of concerns across backend API, data persistence, "
        "AI/PDF services, frontend Streamlit pages, Alembic migrations, and automated pytest suites:"
    )
    rb.table(
        ["Path", "Layer", "Responsibility"],
        [
            ["backend/main.py", "API Gateway", "FastAPI app initialization, CORS, router registration, lifespan"],
            ["backend/core/config.py & security.py", "Security", "pydantic-settings config, Argon2id hashing, JWT creation/verification"],
            ["backend/api/v1/endpoints/", "Controllers", "auth, profile, reports, medications, appointments, chat, admin, dpdp"],
            ["backend/models/ & schemas/", "ORM & DTOs", "SQLAlchemy async models and Pydantic v2 request/response schemas"],
            ["backend/repositories/", "Data Access", "Async CRUD & ownership-filtered queries per domain entity"],
            ["backend/services/", "Business / AI", "pdf_extraction, report_analysis, pii_redaction, rag, groq, triage"],
            ["backend/db/seed_demo_data.py", "Seeding", "Idempotent seeder for 1 Admin, 10 Doctors, 10 Patients & sample data"],
            ["backend/alembic/", "Migrations", "Versioned schema migrations with SQLite batch-mode support"],
            ["frontend/Home.py & pages/", "Presentation", "Homepage + 8 Streamlit workspace pages (Dashboard, AI, Reports, Meds, Appts, Profile, Admin, Auth)"],
            ["frontend/utils/ & assets/", "UI Helpers", "api_client.py, auth_guard.py, style.css (Canva clinical design system)"],
            ["tests/", "QA Suite", "127 automated unit, integration, RBAC, and workflow pytest cases"],
        ],
        col_widths=[2.1, 1.1, 3.1],
    )

    rb.heading_centered("APPENDIX D: SECURITY & DPDP ACT 2023 COMPLIANCE MATRIX", size=14, space_before=16)
    rb.table(
        ["Control Area", "Implementation Mechanism", "Verification Status"],
        [
            ["Password Storage", "Argon2id hashing via argon2-cffi; plaintext never stored or logged", "Verified (pytest)"],
            ["Authentication & Sessions", "HS256 JWT bearer tokens; login accepts email or username; audit logged", "Verified (TC-01..03)"],
            ["Role-Based Access Control", "Backend Depends(require_role) + Frontend auth_guard 403 block on /Admin_Panel", "Verified (TC-04..05)"],
            ["Cross-User Isolation", "All queries filter by current_user.id; unauthorized access returns HTTP 404", "Verified (TC-11)"],
            ["PII Redaction Pipeline", "Regex & entity scrubbing of names, phones, emails, MRNs before LLM calls", "Verified (pytest)"],
            ["Right to Erasure (DPDP)", "Dedicated /api/v1/dpdp endpoints for consent tracking and cascading deletion", "Verified (pytest)"],
        ],
        col_widths=[1.5, 3.4, 1.4],
    )

    rb.save_all()
    print("Full 40-50 page DOCX and PDF generated successfully!")


if __name__ == "__main__":
    generate()
