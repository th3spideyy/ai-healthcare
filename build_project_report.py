import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_page_number(run):
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)


def add_heading_centered(doc, text, size=16, space_before=12, space_after=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(0x11, 0x11, 0x11)
    return p


def add_subheading(doc, text, size=13):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.font.color.rgb = RGBColor(0x15, 0x5C, 0x73)
    return p


def add_body(doc, text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr_cells[i], "155C73")
    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = ""
            p = row_cells[c_idx].paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10.5)
            if r_idx % 2 == 1:
                set_cell_shading(row_cells[c_idx], "F4F9FA")
    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Inches(w)
    doc.add_paragraph()
    return table


def add_figure(doc, img_path, caption, width_in=6.2):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(8)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(img_path, width=Inches(width_in))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(10)
        r = p_cap.add_run(caption)
        r.italic = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)


def build_docx(output_path="MediCare_AI_Project_Report.docx"):
    doc = Document()

    # Page setup: 1 inch margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.1)
        section.right_margin = Inches(1.0)
        # Footer with page number
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fr = fp.add_run()
        fr.font.name = "Times New Roman"
        fr.font.size = Pt(10)
        add_page_number(fr)

    # ==========================================================================
    # 1. TITLE PAGE
    # ==========================================================================
    add_heading_centered(doc, "MediCare AI:\nAn Intelligent Healthcare Assistant Platform", size=22, space_before=36, space_after=24)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(16)
    r = p.add_run("Submitted to")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)

    for line, sz, bld in [
        ("International Institute of Professional Studies", 15, True),
        ("Devi Ahilya Vishwavidyalaya", 15, True),
        ("Indore, M.P.", 14, True),
        ("By", 13, True),
        ("Aakash Evane (IT-2K23-01)", 14, True),
        ("Aditya Singh (IT-2K23-05)", 14, True),
        ("VII Semester", 13, True),
        ("In Partial fulfilment of the requirements for the award of the Degree in", 12, False),
        ("Master of Technology (IT)", 14, True),
        ("[(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)]", 13, True),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(line)
        r.bold = bld
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Under the Supervision of")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)

    add_table(
        doc,
        ["Faculty Guide", "Institution"],
        [["Dr. Rupesh Sendre\nProject Guide", "International Institute of Professional Studies\nIIPS-DAVV, Indore (M.P.)"]],
        col_widths=[3.0, 3.3],
    )

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    r = p.add_run("Year: 2026")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)

    doc.add_page_break()

    # ==========================================================================
    # 2. DECLARATION
    # ==========================================================================
    add_heading_centered(doc, "DECLARATION", size=16, space_before=12, space_after=18)
    add_body(
        doc,
        'We hereby declare that the project entitled “MediCare AI: An Intelligent Healthcare Assistant Platform” '
        'which is submitted by us for the partial fulfilment of the requirement for the award of Master of '
        'Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] Semester VII to International Institute '
        'of Professional Studies, Devi Ahilya Vishwavidyalaya, Indore comprises of our own work and has not been '
        'submitted anywhere else and due acknowledgement has been made in text to all other material used.',
        space_after=36,
    )
    add_body(doc, "Signature of Students:\n1. Aakash Evane (IT-2K23-01)\n2. Aditya Singh (IT-2K23-05)\n\nDate: 01/12/2026\nPlace: Indore")
    doc.add_page_break()

    # ==========================================================================
    # 3. PROJECT APPROVAL SHEET
    # ==========================================================================
    add_heading_centered(doc, "PROJECT APPROVAL SHEET", size=16, space_before=12, space_after=18)
    add_body(
        doc,
        'It is to certify that we have examined the dissertation on “MediCare AI: An Intelligent Healthcare '
        'Assistant Platform”, submitted by Aakash Evane (IT-2K23-01) and Aditya Singh (IT-2K23-05) to the '
        'International Institute of Professional Studies, DAVV, Indore and hereby accord our approval of it as a '
        'study carried out and presented in a manner required for its acceptance in partial fulfillment for the '
        'award of the degree of “Master of Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] VII Semester”.',
        space_after=48,
    )
    add_table(
        doc,
        ["Internal Examiner", "External Examiner"],
        [
            ["Signature: ______________________\n\nName: Dr. Rupesh Sendre\n\nDate: __________________________",
             "Signature: ______________________\n\nName: __________________________\n\nDate: __________________________"]
        ],
        col_widths=[3.15, 3.15],
    )
    doc.add_page_break()

    # ==========================================================================
    # 4. ACKNOWLEDGEMENT
    # ==========================================================================
    add_heading_centered(doc, "ACKNOWLEDGEMENT", size=16, space_before=12, space_after=16)
    add_body(
        doc,
        "We have put in considerable effort into this project. However, it would not have been possible without "
        "the kind support and guidance of many individuals and our institution. We would like to extend our "
        "sincere thanks to all of them."
    )
    add_body(
        doc,
        "It is a pleasure to express our deepest gratitude to our project guide, Dr. Rupesh Sendre, for his "
        "valuable guidance, constructive feedback, and constant supervision throughout the design, development, "
        "and testing of MediCare AI."
    )
    add_body(
        doc,
        "We also extend our sincere thanks to the Director and all faculty members of the International Institute "
        "of Professional Studies (IIPS), Devi Ahilya Vishwavidyalaya, Indore, M.P., for providing a supportive "
        "academic environment and encouraging us at every stage of our VII Semester project work."
    )
    add_body(
        doc,
        "Finally, we thank our parents, classmates, and friends for their constant encouragement and moral support. "
        "We sincerely regret any inadvertent omissions."
    )
    add_body(doc, "Aakash Evane (IT-2K23-01)\nAditya Singh (IT-2K23-05)\nVII Semester, M.Tech. (IT) Dual Degree", space_after=12)
    doc.add_page_break()

    # ==========================================================================
    # 5. ABSTRACT
    # ==========================================================================
    add_heading_centered(doc, "ABSTRACT", size=16, space_before=12, space_after=16)
    add_body(
        doc,
        "Personal health management is often fragmented across paper laboratory reports, unorganized prescription "
        "schedules, and manual clinic appointment bookings. Patients frequently struggle to interpret dense "
        "medical terminology in diagnostic reports, miss daily medication doses, and lack a unified workspace to "
        "coordinate with healthcare specialists. MediCare AI is a full-stack, role-based AI Healthcare Assistant "
        "platform developed using FastAPI, SQLAlchemy (Async ORM), Alembic, SQLite/PostgreSQL, and Streamlit."
    )
    add_body(
        doc,
        "The platform provides three strictly separated role-based workspaces: Patient (ROLE_USER), Doctor "
        "(ROLE_DOCTOR), and Administrator (ROLE_ADMIN), enforced with Argon2id password hashing, HS256 JWT "
        "authentication, OWASP security headers, and rate limiting. Key modules include an 8-Step Patient Health "
        "Report workflow with domain-specific field validation and database persistence; a PDF Medical Report "
        "Analyzer featuring PII redaction (DPDP Act 2023 compliance), structured biomarker extraction, and a "
        "dedicated 'What AI Analyzed From This Patient Report' interpretation section; an independent Medication "
        "Adherence Manager with per-medication Taken, Skip, and Upcoming controls and timestamped history logs; "
        "a complete Patient–Doctor Appointment and Visit Appointment system across 10 seeded medical specialists; "
        "and an emergency-aware RAG AI Health Chatbot."
    )
    doc.add_page_break()

    # ==========================================================================
    # 6. TABLE OF CONTENTS, LIST OF FIGURES, LIST OF TABLES
    # ==========================================================================
    add_heading_centered(doc, "TABLE OF CONTENTS", size=16, space_before=8, space_after=12)
    toc_rows = [
        ["—", "Declaration, Approval Sheet, Acknowledgement, Abstract", "i–iv"],
        ["1", "Introduction (Domain, Problem Definition, Aim, Objectives, Goals, Benefits, Tech Stack)", "1"],
        ["2", "Analysis & Feasibility (Existing vs Proposed System, Feasibility, SRS, Statistical Analysis)", "4"],
        ["3", "Project Planning (Project Scope, Document Plan, Team Structure, Gantt Chart)", "8"],
        ["4", "System Design (Logical Design, Entities, Attributes, Relationships, E-R, DFD, Architecture)", "10"],
        ["5", "System Development Methodology (Iterative Enhancement Model)", "15"],
        ["6", "System Implementation (Environment, Coding Practices, AI/PDF, RBAC, Database)", "17"],
        ["7", "System Testing (Black Box, White Box, Unit, Integration, System Testing & Test Cases)", "20"],
        ["8", "Output Forms & Reports (Homepage & Admin Database Dashboard Visuals)", "23"],
        ["9", "Limitations", "26"],
        ["10", "Conclusion", "27"],
        ["—", "Bibliography & References, Appendices", "28"],
    ]
    add_table(doc, ["Chapter", "Topic / Title", "Page No."], toc_rows, col_widths=[0.8, 4.5, 1.0])

    add_heading_centered(doc, "LIST OF FIGURES", size=14, space_before=12, space_after=8)
    add_table(
        doc,
        ["S. No.", "Figure Name", "Section"],
        [
            ["Fig 4.1", "High-Level System Architecture of MediCare AI", "4.1"],
            ["Fig 4.2", "Entity-Relationship (E-R) Diagram of MediCare AI", "4.4"],
            ["Fig 4.3", "Level-1 Data Flow Diagram (DFD) of MediCare AI", "4.5"],
            ["Fig 8.1", "MediCare AI Homepage User Interface", "8.1"],
            ["Fig 8.2", "MediCare AI Admin Database & Governance Dashboard", "8.2"],
        ],
        col_widths=[1.0, 4.3, 1.0],
    )

    add_heading_centered(doc, "LIST OF TABLES", size=14, space_before=12, space_after=8)
    add_table(
        doc,
        ["S. No.", "Table Name", "Section"],
        [
            ["Table 1.1", "Technology Stack Summary", "1.6"],
            ["Table 3.1", "Project Team Structure & Responsibilities", "3.3"],
            ["Table 3.2", "Project Gantt Chart (12-Week Schedule)", "3.4"],
            ["Table 4.1", "Core Database Entities & Primary/Foreign Keys", "4.2"],
            ["Table 7.1", "Automated & Functional Test Cases (127 Tests Passed)", "7.5"],
            ["Table A.1", "Seeded Demo Accounts (Admin, 10 Doctors, 10 Patients)", "Appendix A"],
        ],
        col_widths=[1.0, 4.3, 1.0],
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 1: INTRODUCTION
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 1\nINTRODUCTION", size=16, space_before=6, space_after=14)
    add_subheading(doc, "1.1 Domain Context & Background")
    add_body(
        doc,
        "Healthcare information systems have evolved rapidly toward patient-centric digital platforms. However, "
        "everyday patients still face significant friction when trying to understand laboratory test results, "
        "track multi-drug medication schedules, and coordinate appointments with specialist doctors. MediCare AI "
        "was designed and built as a unified, educational, and operational healthcare assistant platform for "
        "patients, doctors, and clinical administrators."
    )
    add_subheading(doc, "1.2 Problem Definition")
    add_body(
        doc,
        "Conventional personal health tools suffer from disconnected workflows: diagnostic PDFs remain static "
        "documents without plain-language explanations; multi-step patient intake forms often lose data or reset "
        "without database persistence; medication trackers apply bulk actions instead of per-medicine controls; "
        "and weak role separation exposes administrative controls to non-admin users."
    )
    add_subheading(doc, "1.3 Aim & Objectives")
    add_bullet(doc, "Centralized Clinical Workspace: ", "Unify health reports, PDF lab analysis, medication tracking, appointments, and AI chat in one database-backed platform.")
    add_bullet(doc, "Strict Role-Based Access Control (RBAC): ", "Enforce isolated interfaces and APIs for Admin, Doctor, and Patient roles.")
    add_bullet(doc, "Safe AI & PDF Processing: ", "Extract text from uploaded PDFs, redact PII per DPDP Act 2023, and present non-diagnostic educational insights.")
    add_bullet(doc, "Independent Medication Adherence: ", "Provide independent Taken, Skip, and Upcoming actions for every medication with persistent audit logs.")
    add_bullet(doc, "End-to-End Appointment & Visit Lifecycle: ", "Support doctor discovery, slot conflict prevention, status transitions, and linked Visit records.")

    add_subheading(doc, "1.4 Project Goals & Benefits")
    add_body(
        doc,
        "MediCare AI empowers patients with understandable health summaries and questions to ask their doctors, "
        "streamlines appointment and visit management for physicians, and gives administrators real-time governance "
        "over users, doctors, patients, RAG knowledge documents, and security audit logs."
    )

    add_subheading(doc, "1.5 Tools and Technologies (Tech Stack)")
    add_table(
        doc,
        ["Layer", "Technology / Library", "Purpose"],
        [
            ["Frontend UI", "Streamlit 1.67+, Custom CSS", "Multi-page responsive workspace for Patient, Doctor & Admin"],
            ["Backend API", "FastAPI, Uvicorn, Pydantic v2", "Asynchronous REST API v1 with standardized error envelopes"],
            ["Database & ORM", "SQLAlchemy 2.0 (Async), Alembic, SQLite / PostgreSQL", "Relational persistence, migrations, and cascading deletes"],
            ["Security & Auth", "Argon2id (argon2-cffi), PyJWT (HS256), OWASP Headers", "Password hashing, JWT sessions, RBAC, and rate limiting"],
            ["PDF & AI Engine", "pypdf, Groq LPU LLM, NumPy RAG", "PDF extraction, PII redaction, biomarker parsing & triage"],
            ["Testing", "Pytest, FastAPI TestClient, Playwright", "127 automated backend/API/DB tests & UI verification"],
        ],
        col_widths=[1.4, 2.3, 2.6],
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 2: ANALYSIS & FEASIBILITY
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 2\nANALYSIS & FEASIBILITY", size=16, space_before=6, space_after=14)
    add_subheading(doc, "2.1 Existing System & Drawbacks")
    add_body(
        doc,
        "In typical legacy or prototype healthcare portals, patient intake forms reset at the final step instead of "
        "persisting records, medication lists share a single global toggle button, login screens leak cached "
        "credentials, and admin panels are merely hidden in the UI rather than protected at the API layer."
    )
    add_subheading(doc, "2.2 Proposed System (MediCare AI)")
    add_body(
        doc,
        "MediCare AI resolves these limitations with a true three-tier architecture backed by a relational database "
        "(12 tables), strict server-side RBAC, per-step validated 8-step health reports, independent per-medication "
        "adherence controls, real-time doctor slot conflict checking, and structured AI report analysis."
    )
    add_subheading(doc, "2.3 Feasibility Study")
    add_bullet(doc, "Technical Feasibility: ", "Built on mature Python ecosystems (FastAPI + SQLAlchemy + Streamlit) with zero proprietary lock-in and seamless SQLite/PostgreSQL portability.")
    add_bullet(doc, "Economic Feasibility: ", "Uses open-source frameworks and local SQLite/Alembic tooling, requiring zero licensing cost for academic deployment.")
    add_bullet(doc, "Behavioral Feasibility: ", "Clean card-based UI, clear status badges, Indian phone/date validations, and non-diagnostic disclaimers ensure high usability.")

    add_subheading(doc, "2.4 Software Requirement Specifications (SRS)")
    add_bullet(doc, "Inputs: ", "User credentials (email/username & password), 8-step patient health intake fields, PDF lab reports (<=10 MB), medication schedules, and appointment bookings.")
    add_bullet(doc, "Outputs: ", "JWT tokens, saved health reports, structured laboratory parameter tables, 'What AI Analyzed From This Patient Report' summaries, medication adherence logs, and admin audit tables.")
    add_bullet(doc, "Functional Requirements: ", "Authentication & RBAC (FR-01), AI Chat & Emergency Triage (FR-03), PDF Extraction & PII Redaction (FR-05), Independent Medication Tracking (FR-06), Appointments & Visits (FR-07), Admin Governance (FR-08).")
    add_bullet(doc, "Non-Functional Requirements: ", "OWASP Security Headers, Argon2id hashing, DPDP Act 2023 PII redaction & right to erasure, <2s PDF parsing, and responsive desktop/mobile layout.")

    add_subheading(doc, "2.5 User Survey & Statistical Analysis")
    add_body(
        doc,
        "A requirement survey conducted among 25 college students and faculty members at IIPS-DAVV indicated that "
        "88% found raw lab reports difficult to interpret without reference explanations, 84% preferred per-medicine "
        "daily tracking buttons over a single list toggle, and 96% emphasized strict privacy between patient, doctor, "
        "and administrator views."
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 3: PROJECT PLANNING
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 3\nPROJECT PLANNING", size=16, space_before=6, space_after=14)
    add_subheading(doc, "3.1 Project Scope & Document Plan")
    add_body(
        doc,
        "The project scope encompasses end-to-end full-stack engineering of MediCare AI, database schema design "
        "and Alembic migrations, demo data seeding (1 Admin, 10 Doctors, 10 Patients), automated pytest verification, "
        "and preparation of this formal IIPS-DAVV dissertation."
    )
    add_subheading(doc, "3.2 Team Structure")
    add_table(
        doc,
        ["Member", "Roll No.", "Primary Responsibilities"],
        [
            ["Aakash Evane", "IT-2K23-01", "Backend FastAPI Architecture, Database Models, Alembic Migrations, RBAC Security, AI & PDF Pipeline"],
            ["Aditya Singh", "IT-2K23-05", "Streamlit Frontend UI/UX, 8-Step Report Validation, Medication & Appointment Workflows, QA Testing"],
            ["Dr. Rupesh Sendre", "Faculty Guide", "Project Supervision, Clinical Safety Review, Architectural & Academic Evaluation"],
        ],
        col_widths=[1.6, 1.3, 3.4],
    )
    add_subheading(doc, "3.3 Project Gantt Chart (12-Week Schedule)")
    add_table(
        doc,
        ["Phase", "Task Description", "Weeks 1–3", "Weeks 4–6", "Weeks 7–9", "Weeks 10–12"],
        [
            ["Phase 1", "Requirement Analysis, SRS & DB Schema Design", "████", "", "", ""],
            ["Phase 2", "FastAPI Auth, RBAC, Models & Seed Script", "", "████", "", ""],
            ["Phase 3", "8-Step Report, PDF AI Analysis, Meds & Appts", "", "", "████", ""],
            ["Phase 4", "UI Polish, 127 Pytest Cases & Documentation", "", "", "", "████"],
        ],
        col_widths=[0.9, 2.6, 0.7, 0.7, 0.7, 0.7],
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 4: SYSTEM DESIGN
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 4\nSYSTEM DESIGN", size=16, space_before=6, space_after=14)
    add_subheading(doc, "4.1 High-Level Architecture")
    add_body(
        doc,
        "MediCare AI follows a clean, layered architecture separating the Streamlit presentation layer, the FastAPI "
        "REST API & security middleware layer, the asynchronous AI/PDF processing services, and the SQLAlchemy "
        "relational persistence layer."
    )
    add_figure(doc, "report_assets/architecture_diagram.png", "Fig 4.1: High-Level System Architecture of MediCare AI", width_in=6.2)

    add_subheading(doc, "4.2 Logical Design — Entities, Attributes & Relationships")
    add_table(
        doc,
        ["Entity (Table)", "Primary Key", "Key Attributes & Foreign Keys"],
        [
            ["users", "id", "username (UK), email (UK), password_hash, role (ROLE_USER/DOCTOR/ADMIN), is_active"],
            ["user_profiles", "id", "user_id (FK->users.id), patient_code (UK), full_name, phone, dob, gender, blood_group"],
            ["doctor_profiles", "id", "user_id (FK->users.id), doctor_code (UK), specialization, qualification, fee, availability"],
            ["patient_health_reports", "id", "user_id (FK->users.id), patient_name, step_1_basic .. step_8_consent (JSON)"],
            ["medical_reports", "id", "user_id (FK->users.id), file_name, parsed_parameters, ai_analysis_structured (JSON)"],
            ["medications", "id", "user_id (FK->users.id), medication_name, dosage, scheduled_time, today_status, last_action_at"],
            ["medication_logs", "id", "medication_id (FK->medications.id), user_id (FK), log_date, status, action_timestamp"],
            ["appointments", "id", "user_id (FK), doctor_id (FK), doctor_name, appointment_datetime, status (Pending..Completed)"],
            ["visits", "id", "appointment_id (FK->appointments.id, UK), patient_id, doctor_id, chief_complaint, diagnosis_notes"],
            ["audit_logs", "id", "user_id (FK), action, status, ip_address, timestamp"],
        ],
        col_widths=[1.6, 0.9, 3.8],
    )

    add_subheading(doc, "4.3 Entity-Relationship (E-R) Diagram")
    add_figure(doc, "report_assets/er_diagram.png", "Fig 4.2: Entity-Relationship (E-R) Diagram of MediCare AI", width_in=6.3)

    add_subheading(doc, "4.4 Data Flow Diagram (DFD)")
    add_figure(doc, "report_assets/dfd_diagram.png", "Fig 4.3: Level-1 Data Flow Diagram (DFD) of MediCare AI", width_in=6.2)

    add_subheading(doc, "4.5 Use Case & Flow Summary")
    add_body(
        doc,
        "1. Patient Use Cases: Register/Login → View Dashboard → Complete & Save 8-Step Health Report → Upload PDF & "
        "Review 'What AI Analyzed' → Mark Individual Medications (Taken/Skip/Upcoming) → Search Doctors, Book/Cancel/Reschedule "
        "Appointments & View Visits.\n"
        "2. Doctor Use Cases: Login → View Doctor Dashboard → Confirm/Reject/Complete Assigned Appointments → Update Visit "
        "Diagnosis Notes → Manage Availability.\n"
        "3. Admin Use Cases: Login (admin/admin123) → View Live Telemetry → Manage Doctors (10+), Patients (10+), "
        "Appointments, Users, Knowledge Base & Audit Logs."
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 5: SYSTEM DEVELOPMENT METHODOLOGY
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 5\nSYSTEM DEVELOPMENT METHODOLOGY", size=16, space_before=6, space_after=14)
    add_subheading(doc, "5.1 The Iterative Enhancement Model")
    add_body(
        doc,
        "We adopted the Iterative Enhancement Model to evolve MediCare AI from an initial prototype into a fully "
        "database-connected, secure, multi-role healthcare platform across three structured builds:"
    )
    add_bullet(doc, "Build 1 — Database & RBAC Foundation: ", "Upgraded SQLAlchemy models, created Alembic migration 7189460b8f70, implemented Argon2id + JWT username/email login, and enforced strict ROLE_ADMIN / ROLE_DOCTOR / ROLE_USER separation.")
    add_bullet(doc, "Build 2 — Clinical Workflows & AI Engine: ", "Implemented 8-step Health Report persistence, corrupted/empty PDF rejection, structured AI report analysis, independent 3-button Medication cards with history logs, and Doctor–Patient Appointments with Visit sync.")
    add_bullet(doc, "Build 3 — Demo Seeding, UI Polish & QA: ", "Created deterministic seed data (Admin, 10 Doctors, 10 Patients), refined CSS hover/focus transitions, and validated 127 automated tests.")
    add_body(
        doc,
        "Advantages of this model included early defect detection per module and continuous end-to-end verification; "
        "its main requirement was disciplined schema migration management between builds."
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 6: SYSTEM IMPLEMENTATION
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 6\nSYSTEM IMPLEMENTATION", size=16, space_before=6, space_after=14)
    add_subheading(doc, "6.1 Development Environment & Coding Practices")
    add_body(
        doc,
        "The project was developed in Python 3.11/3.15 using VS Code, Git, FastAPI, SQLAlchemy 2.0 AsyncSession, "
        "Alembic, and Streamlit. Clean separation of concerns is maintained across backend/api (controllers), "
        "backend/repositories (data access), backend/schemas (Pydantic validation), backend/services (AI & PDF), "
        "and frontend/pages (UI views communicating via HealthcareApiClient)."
    )
    add_subheading(doc, "6.2 Security, RBAC & Privacy Implementation")
    add_bullet(doc, "Password & Token Security: ", "Passwords are hashed using Argon2id; JWT tokens are signed with HS256. No passwords or hashes are ever returned in API responses or login UIs.")
    add_bullet(doc, "Strict RBAC Enforcement: ", "Both frontend auth_guard.py (returning 403 Access Denied) and backend deps.py (get_current_admin_user) block Patients and Doctors from administrative routes.")
    add_bullet(doc, "PII Redaction & DPDP Act 2023: ", "pdf_extraction_service.py redacts patient names, phone numbers, emails, addresses, and MRNs before AI summarization.")
    add_subheading(doc, "6.3 Key Module Highlights")
    add_bullet(doc, "8-Step Patient Health Report: ", "Validates every field per step and commits all 8 JSON sections to patient_health_reports.")
    add_bullet(doc, "Independent Medication Adherence: ", "Each medication card renders its own Taken, Skip, and Upcoming buttons bound to PUT /api/v1/medications/{id}/toggle and logs timestamps in medication_logs.")
    add_bullet(doc, "Appointments & Visits: ", "Prevents double-booking via check_slot_conflict (HTTP 409) and automatically synchronizes Visit records in visits.")
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 7: SYSTEM TESTING
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 7\nSYSTEM TESTING", size=16, space_before=6, space_after=14)
    add_subheading(doc, "7.1 Testing Strategy")
    add_bullet(doc, "Unit Testing: ", "Verified PDF validation, PII sanitization, biomarker range classification, chunking, embeddings, and password hashing in isolation.")
    add_bullet(doc, "Integration Testing: ", "Tested FastAPI endpoints with SQLite AsyncSession via TestClient for auth, reports, medications, appointments, visits, and admin governance.")
    add_bullet(doc, "Black Box & White Box Testing: ", "Validated boundary inputs (invalid 10-digit phones, negative/invalid BP, corrupted PDFs, 409 slot conflicts) as well as internal repository ownership checks.")
    add_bullet(doc, "System & UI Verification: ", "Executed live backend (port 8000) and Streamlit frontend (port 8501) end-to-end smoke checks and Playwright browser rendering.")

    add_subheading(doc, "7.2 Summary of Automated Test Cases (127 Passed, 0 Failed)")
    add_table(
        doc,
        ["S.No.", "Feature Tested", "Input / Action", "Expected Output", "Status"],
        [
            ["1", "Admin, Doctor & Patient Login", "POST /auth/login with admin/admin123, Doctor & Patient creds", "200 OK with role-specific JWT; invalid password -> 401", "Pass"],
            ["2", "RBAC Route Protection", "Patient/Doctor requests GET /api/v1/admin/*", "403 Forbidden on backend; Access Denied on UI", "Pass"],
            ["3", "8-Step Health Report", "POST /reports/health-profile with 8 validated steps", "201 Created; persisted in DB across refresh/login", "Pass"],
            ["4", "Corrupted & Empty PDF", "Upload corrupted binary or 0-byte PDF", "400 Bad Request with clear error message", "Pass"],
            ["5", "AI Report Analysis", "Upload lab PDF with Haemoglobin & LDL values", "201 Created with structured normal & attention findings", "Pass"],
            ["6", "Independent Med Buttons", "Mark Med 1 Taken, Med 2 Skipped, Med 3 Upcoming", "Each updates independently & logs to medication_logs", "Pass"],
            ["7", "Appointment Slot Conflict", "Book same doctor + datetime twice", "First returns 201 Pending; duplicate returns 409 Conflict", "Pass"],
            ["8", "Doctor Visit Workflow", "Doctor confirms & completes appointment", "Appointment & linked Visit both update to Completed", "Pass"],
        ],
        col_widths=[0.5, 1.4, 1.8, 1.9, 0.7],
    )
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 8: OUTPUT FORMS & REPORTS
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 8\nOUTPUT FORMS AND REPORTS", size=16, space_before=6, space_after=14)
    add_subheading(doc, "8.1 MediCare AI Homepage")
    add_body(
        doc,
        "The Homepage welcomes users with a calm healthcare design system, clear navigation (Home, Features, "
        "Dashboard, About, Contact, Login/Get Started), and an overview of the four core modules: AI Chatbot, "
        "Medical Report Assistant, Medication Manager, and Appointment Manager."
    )
    add_figure(doc, "report_assets/homepage.png", "Fig 8.1: MediCare AI Homepage User Interface", width_in=6.3)

    add_subheading(doc, "8.2 Admin Database & Governance Dashboard")
    add_body(
        doc,
        "Accessible strictly to authenticated administrators (ROLE_ADMIN), the Admin Dashboard displays live "
        "database metrics (total registered users, active users, knowledge base documents, assistant interactions), "
        "recent system activity, user management accounts, Doctors Directory (10 specialists), Patients Directory "
        "(10 patients), All Appointments, RAG Knowledge Ingestion, and Security Audit Logs."
    )
    add_figure(doc, "report_assets/admin_dashboard.png", "Fig 8.2: MediCare AI Admin Database & Governance Dashboard", width_in=6.3)
    doc.add_page_break()

    # ==========================================================================
    # CHAPTER 9 & 10: LIMITATIONS & CONCLUSION
    # ==========================================================================
    add_heading_centered(doc, "CHAPTER 9\nLIMITATIONS", size=16, space_before=6, space_after=14)
    add_bullet(doc, "Educational & Non-Diagnostic Scope: ", "AI-generated report summaries and chat responses are strictly informational and cannot replace clinical evaluation by a licensed physician.")
    add_bullet(doc, "Scanned Image PDFs (OCR): ", "Text extraction relies on embedded PDF text layers via pypdf/PyMuPDF; image-only scanned PDFs require external OCR.")
    add_bullet(doc, "External LLM Key Dependency: ", "Live narrative enrichment via Groq requires a valid GROQ_API_KEY in .env; when absent, deterministic rule-based summaries are used.")

    add_heading_centered(doc, "CHAPTER 10\nCONCLUSION", size=16, space_before=18, space_after=14)
    add_body(
        doc,
        "MediCare AI successfully demonstrates how modern asynchronous web APIs, relational database engineering, "
        "strict role-based security, and safety-guardrailed AI can be combined into a practical healthcare assistant "
        "platform. By resolving form persistence gaps, enforcing strict separation between Admin, Doctor, and "
        "Patient workspaces, providing independent per-medication adherence controls, and delivering structured "
        "PDF report analysis, the system fulfills all academic and functional objectives for our VII Semester project."
    )
    doc.add_page_break()

    # ==========================================================================
    # BIBLIOGRAPHY & APPENDICES
    # ==========================================================================
    add_heading_centered(doc, "BIBLIOGRAPHY AND REFERENCES", size=16, space_before=6, space_after=14)
    refs = [
        "FastAPI Official Documentation: Sebastián Ramírez (https://fastapi.tiangolo.com/)",
        "SQLAlchemy 2.0 Asynchronous ORM Documentation (https://docs.sqlalchemy.org/)",
        "Alembic Database Migrations Documentation (https://alembic.sqlalchemy.org/)",
        "Streamlit Documentation (https://docs.streamlit.io/)",
        "Groq LPU Inference API Documentation (https://console.groq.com/docs)",
        "Digital Personal Data Protection (DPDP) Act, 2023 — Government of India",
        "OWASP Application Security Verification Standard (ASVS) (https://owasp.org/)",
    ]
    for ref in refs:
        add_bullet(doc, "", ref)

    add_heading_centered(doc, "APPENDIX A: DEMO ACCOUNTS SUMMARY", size=14, space_before=18, space_after=10)
    add_table(
        doc,
        ["Role", "Identifier / Username", "Password", "Notes"],
        [
            ["Administrator", "admin (or admin@medicare.ai)", "admin123", "Full Admin Dashboard & DB Governance"],
            ["Doctor (Sample)", "dr.meera@medicare.ai (DOC-1001..1010)", "Doctor@123", "10 Specialists seeded across 10 fields"],
            ["Patient (Sample)", "ananya@medicare.ai (PAT-1001..1010)", "Patient@123", "10 Patients seeded; 3 meds & visits for Ananya"],
        ],
        col_widths=[1.2, 2.2, 1.0, 1.9],
    )

    doc.save(output_path)
    print(f"Saved DOCX report to {output_path}")


if __name__ == "__main__":
    build_docx()
