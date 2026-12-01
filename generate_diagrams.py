import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("report_assets", exist_ok=True)


def draw_box(ax, x, y, w, h, title, fields=None, header_color="#155c73", body_color="#ffffff", border_color="#155c73"):
    # Body
    rect = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.6, edgecolor=border_color, facecolor=body_color, zorder=2
    )
    ax.add_patch(rect)
    # Header bar
    hh = 0.42
    hdr = patches.FancyBboxPatch(
        (x, y + h - hh), w, hh, boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.2, edgecolor=border_color, facecolor=header_color, zorder=3
    )
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hh / 2, title, color="white", fontsize=9.5, fontweight="bold", ha="center", va="center", zorder=4)
    if fields:
        start_y = y + h - hh - 0.22
        for idx, fld in enumerate(fields):
            ax.text(x + 0.12, start_y - idx * 0.24, fld, color="#193648", fontsize=8, family="monospace", ha="left", va="center", zorder=4)


def make_er_diagram():
    fig, ax = plt.subplots(figsize=(14, 9.5), dpi=220)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9.5)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fbfc")

    ax.text(7, 9.15, "Entity-Relationship (E-R) Diagram — MediCare AI", fontsize=14, fontweight="bold", color="#193648", ha="center")

    draw_box(ax, 5.1, 6.2, 3.8, 2.4, "USERS (PK: id)", [
        "PK  id : Integer",
        "UK  username : String(80)",
        "UK  email : String(255)",
        "    password_hash : String",
        "    role : ROLE_USER|DOCTOR|ADMIN",
        "    is_active : Boolean",
        "    created_at / updated_at",
    ], header_color="#087c76", border_color="#087c76")

    draw_box(ax, 0.4, 6.4, 3.6, 2.2, "USER_PROFILES (1:1)", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "UK  patient_code : PAT-xxxx",
        "    full_name, phone, dob",
        "    gender, blood_group",
        "    height_cm, weight_kg, city",
    ], header_color="#176a9a", border_color="#176a9a")

    draw_box(ax, 10.0, 6.4, 3.6, 2.2, "DOCTOR_PROFILES (1:1)", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "UK  doctor_code : DOC-xxxx",
        "    full_name, specialization",
        "    qualification, experience_yrs",
        "    consultation_fee, availability",
    ], header_color="#176a9a", border_color="#176a9a")

    draw_box(ax, 0.4, 3.3, 3.6, 2.3, "PATIENT_HEALTH_REPORTS", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "    report_title, patient_name",
        "    step_1_basic .. step_4 (JSON)",
        "    step_5_meds .. step_8 (JSON)",
        "    status : Submitted",
    ], header_color="#155c73", border_color="#155c73")

    draw_box(ax, 5.1, 3.3, 3.8, 2.3, "APPOINTMENTS (1:N)", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "FK  doctor_id -> users.id",
        "    doctor_name, specialty",
        "    appointment_datetime",
        "    status : Pending|Confirmed|...",
    ], header_color="#155c73", border_color="#155c73")

    draw_box(ax, 10.0, 3.3, 3.6, 2.3, "VISITS (1:1 w/ Appointment)", [
        "PK  id : Integer",
        "FK  appointment_id -> appts.id",
        "FK  patient_id, doctor_id",
        "    visit_date, visit_time",
        "    chief_complaint, diagnosis",
        "    status : Scheduled|Completed",
    ], header_color="#155c73", border_color="#155c73")

    draw_box(ax, 0.4, 0.4, 3.6, 2.2, "MEDICAL_REPORTS (PDF)", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "    file_name, file_path",
        "    parsed_parameters (JSON)",
        "    ai_summary, ai_structured",
        "    uploaded_at : DateTime",
    ], header_color="#2e5aac", border_color="#2e5aac")

    draw_box(ax, 5.1, 0.4, 3.8, 2.2, "MEDICATIONS & MED_LOGS", [
        "PK  id : Integer",
        "FK  user_id -> users.id",
        "    medication_name, dosage",
        "    frequency, scheduled_time",
        "    today_status : Taken|Skip|Upc",
        "1:N medication_logs (timestamp)",
    ], header_color="#2e5aac", border_color="#2e5aac")

    draw_box(ax, 10.0, 0.4, 3.6, 2.2, "RAG & AUDIT_LOGS", [
        "    conversations & messages",
        "    knowledge_documents",
        "    document_chunks (384-d vec)",
        "    audit_logs (user_id, action,",
        "    status, ip_address, ts)",
    ], header_color="#4a6873", border_color="#4a6873")

    # Relationship lines
    lines = [
        ((5.1, 7.5), (4.0, 7.5), "1 : 1"),
        ((8.9, 7.5), (10.0, 7.5), "1 : 1"),
        ((5.1, 6.6), (2.2, 5.6), "1 : N"),
        ((7.0, 6.2), (7.0, 5.6), "1 : N"),
        ((8.9, 4.4), (10.0, 4.4), "1 : 1"),
        ((5.5, 6.2), (2.2, 2.6), "1 : N"),
        ((6.3, 6.2), (6.3, 2.6), "1 : N"),
        ((8.3, 6.2), (11.5, 2.6), "1 : N"),
    ]
    for (x1, y1), (x2, y2), lbl in lines:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-", lw=1.5, color="#547382"), zorder=1)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, lbl, fontsize=8, fontweight="bold",
                color="#087c76", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#cce9e2"), ha="center")

    plt.tight_layout()
    plt.savefig("report_assets/er_diagram.png", dpi=220)
    plt.close()


def make_architecture_diagram():
    fig, ax = plt.subplots(figsize=(13, 7.5), dpi=220)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.5)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fbfc")

    ax.text(6.5, 7.1, "High-Level System Architecture — MediCare AI", fontsize=14, fontweight="bold", color="#193648", ha="center")

    draw_box(ax, 0.5, 4.6, 3.3, 2.0, "Presentation Layer (Streamlit)", [
        "• Home & Role-Aware Navigation",
        "• Patient Workspace & 8-Step Form",
        "• Doctor Appointments & Visits UI",
        "• Admin Governance Dashboard",
        "• Centralized HealthcareApiClient",
    ], header_color="#176a9a", border_color="#176a9a")

    draw_box(ax, 4.8, 4.6, 3.4, 2.0, "API & Security Layer (FastAPI)", [
        "• REST API v1 (/api/v1/*)",
        "• JWT (HS256) + Argon2id Auth",
        "• Strict RBAC (Admin/Doctor/User)",
        "• OWASP Headers & Rate Limiter",
        "• Pydantic Schema Validation",
    ], header_color="#087c76", border_color="#087c76")

    draw_box(ax, 9.2, 4.6, 3.3, 2.0, "AI & Document Engine", [
        "• pypdf / PyMuPDF Text Extraction",
        "• PII Redaction (DPDP Act 2023)",
        "• Lab Biomarker Parser & Ranges",
        "• Groq LPU LLM & RAG Pipeline",
        "• Emergency Red-Flag Triage",
    ], header_color="#155c73", border_color="#155c73")

    draw_box(ax, 2.2, 1.0, 8.6, 2.1, "Persistence & Data Layer (SQLAlchemy 2.0 + Alembic + SQLite / PostgreSQL)", [
        "• users, user_profiles, doctor_profiles, audit_logs",
        "• patient_health_reports (8-step JSON), medical_reports (PDF & AI analysis)",
        "• medications, medication_logs (independent Taken/Skip/Upcoming history)",
        "• appointments, visits (1:1 linked clinical visits), knowledge_documents, document_chunks",
    ], header_color="#193c4c", border_color="#193c4c")

    # Arrows
    ax.annotate("", xy=(4.8, 5.6), xytext=(3.8, 5.6), arrowprops=dict(arrowstyle="<->", lw=2, color="#176a9a"))
    ax.text(4.3, 5.8, "HTTP/JSON\nBearer JWT", fontsize=8, ha="center", color="#193648", fontweight="bold")

    ax.annotate("", xy=(9.2, 5.6), xytext=(8.2, 5.6), arrowprops=dict(arrowstyle="<->", lw=2, color="#087c76"))
    ax.text(8.7, 5.8, "Async\nServices", fontsize=8, ha="center", color="#193648", fontweight="bold")

    ax.annotate("", xy=(6.5, 3.1), xytext=(6.5, 4.6), arrowprops=dict(arrowstyle="<->", lw=2, color="#155c73"))
    ax.text(7.3, 3.85, "AsyncSession ORM\n(aiosqlite / asyncpg)", fontsize=8.5, ha="center", color="#193648", fontweight="bold")

    plt.tight_layout()
    plt.savefig("report_assets/architecture_diagram.png", dpi=220)
    plt.close()


def make_dfd_diagram():
    fig, ax = plt.subplots(figsize=(13, 7), dpi=220)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fbfc")

    ax.text(6.5, 6.6, "Level-1 Data Flow Diagram (DFD) — MediCare AI", fontsize=14, fontweight="bold", color="#193648", ha="center")

    draw_box(ax, 0.5, 4.5, 2.6, 1.4, "Patient (ROLE_USER)", [
        "• Register / Login",
        "• 8-Step Report & PDF",
        "• Meds & Appointments",
    ], header_color="#176a9a")

    draw_box(ax, 0.5, 1.0, 2.6, 1.4, "Doctor (ROLE_DOCTOR)", [
        "• View Assigned Appts",
        "• Confirm/Reject/Complete",
        "• Update Visit Notes",
    ], header_color="#087c76")

    draw_box(ax, 9.9, 4.5, 2.6, 1.4, "Admin (ROLE_ADMIN)", [
        "• Manage Doctors/Patients",
        "• View Appointments",
        "• Audit & RAG Docs",
    ], header_color="#193c4c")

    draw_box(ax, 4.6, 3.5, 3.8, 2.0, "MediCare AI Core Engine", [
        "1.0 Auth & RBAC Gateway",
        "2.0 Report & AI PDF Analyzer",
        "3.0 Medication Adherence Tracker",
        "4.0 Appointment & Visit Manager",
    ], header_color="#155c73")

    draw_box(ax, 4.6, 0.7, 3.8, 1.5, "D1: Relational Healthcare DB", [
        "users, profiles, doctors, reports,",
        "medications, logs, appointments, visits",
    ], header_color="#2e5aac")

    draw_box(ax, 9.9, 1.0, 2.6, 1.4, "External AI (Groq LLM)", [
        "• De-identified Text",
        "• Educational Summary",
    ], header_color="#4a6873")

    ax.annotate("", xy=(4.6, 4.9), xytext=(3.1, 5.1), arrowprops=dict(arrowstyle="<->", lw=1.8, color="#176a9a"))
    ax.annotate("", xy=(4.6, 4.0), xytext=(3.1, 1.8), arrowprops=dict(arrowstyle="<->", lw=1.8, color="#087c76"))
    ax.annotate("", xy=(8.4, 4.9), xytext=(9.9, 5.1), arrowprops=dict(arrowstyle="<->", lw=1.8, color="#193c4c"))
    ax.annotate("", xy=(6.5, 2.2), xytext=(6.5, 3.5), arrowprops=dict(arrowstyle="<->", lw=1.8, color="#2e5aac"))
    ax.annotate("", xy=(9.9, 1.7), xytext=(8.4, 3.8), arrowprops=dict(arrowstyle="<->", lw=1.8, color="#4a6873"))

    plt.tight_layout()
    plt.savefig("report_assets/dfd_diagram.png", dpi=220)
    plt.close()


if __name__ == "__main__":
    make_er_diagram()
    make_architecture_diagram()
    make_dfd_diagram()
    print("Generated ER, Architecture, and DFD diagrams.")
