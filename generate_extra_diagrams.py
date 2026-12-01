import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("report_assets", exist_ok=True)


def make_usecase_diagram():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=220)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fbfc")

    ax.text(6.5, 7.65, "Use Case Diagram — MediCare AI Healthcare Platform", fontsize=14, fontweight="bold", color="#193648", ha="center")

    # System boundary
    sys_box = patches.FancyBboxPatch((3.2, 0.5), 6.6, 6.8, boxstyle="round,pad=0.05,rounding_size=0.15",
                                     linewidth=2, edgecolor="#155c73", facecolor="#ffffff", zorder=1)
    ax.add_patch(sys_box)
    ax.text(6.5, 7.05, "MediCare AI System Boundary", fontsize=11, fontweight="bold", color="#155c73", ha="center", zorder=2)

    use_cases = [
        (6.5, 6.4, "Register / Login (JWT + RBAC)"),
        (6.5, 5.7, "Complete & Save 8-Step Health Report"),
        (6.5, 5.0, "Upload PDF & View AI Analysis"),
        (6.5, 4.3, "Track Individual Meds (Taken/Skip/Upcoming)"),
        (6.5, 3.6, "Search Doctors & Book Appointment"),
        (6.5, 2.9, "Confirm / Reject / Complete Visit"),
        (6.5, 2.2, "AI Health Chatbot & Triage"),
        (6.5, 1.5, "Manage Doctors, Patients & Audit Logs"),
        (6.5, 0.85, "Ingest RAG Clinical Guidelines"),
    ]
    for cx, cy, lbl in use_cases:
        ell = patches.Ellipse((cx, cy), 4.8, 0.48, linewidth=1.4, edgecolor="#087c76", facecolor="#eaf6f4", zorder=2)
        ax.add_patch(ell)
        ax.text(cx, cy, lbl, fontsize=9, fontweight="bold", color="#193648", ha="center", va="center", zorder=3)

    # Actors
    def draw_actor(x, y, name, color):
        box = patches.FancyBboxPatch((x - 1.1, y - 0.35), 2.2, 0.7, boxstyle="round,pad=0.04,rounding_size=0.1",
                                     linewidth=1.8, edgecolor=color, facecolor=color, zorder=3)
        ax.add_patch(box)
        ax.text(x, y, name, fontsize=10, fontweight="bold", color="white", ha="center", va="center", zorder=4)

    draw_actor(1.3, 5.0, "Patient\n(ROLE_USER)", "#176a9a")
    draw_actor(1.3, 2.5, "Doctor\n(ROLE_DOCTOR)", "#087c76")
    draw_actor(11.6, 3.8, "Administrator\n(ROLE_ADMIN)", "#193c4c")

    # Patient connections
    for cy in [6.4, 5.7, 5.0, 4.3, 3.6, 2.2]:
        ax.plot([2.4, 4.1], [5.0, cy], color="#176a9a", lw=1.3, zorder=1)
    # Doctor connections
    for cy in [6.4, 3.6, 2.9, 5.0]:
        ax.plot([2.4, 4.1], [2.5, cy], color="#087c76", lw=1.3, zorder=1)
    # Admin connections
    for cy in [6.4, 1.5, 0.85]:
        ax.plot([10.5, 8.9], [3.8, cy], color="#193c4c", lw=1.3, zorder=1)

    plt.tight_layout()
    plt.savefig("report_assets/usecase_diagram.png", dpi=220)
    plt.close()


def make_flowchart_diagram():
    fig, ax = plt.subplots(figsize=(12, 8.5), dpi=220)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    fig.patch.set_facecolor("#f8fbfc")

    ax.text(6, 8.15, "Application Workflow & RBAC Flowchart — MediCare AI", fontsize=14, fontweight="bold", color="#193648", ha="center")

    def node(x, y, w, h, text, fc="#ffffff", ec="#155c73", tc="#193648"):
        p = patches.FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                                   linewidth=1.7, edgecolor=ec, facecolor=fc, zorder=2)
        ax.add_patch(p)
        ax.text(x, y, text, fontsize=9, fontweight="bold", color=tc, ha="center", va="center", zorder=3)

    node(6, 7.5, 3.2, 0.55, "User Opens MediCare AI", fc="#176a9a", ec="#176a9a", tc="white")
    node(6, 6.45, 4.0, 0.6, "Login with Email/Username & Password\n(Argon2id Verification + JWT Issue)", fc="#eaf6f4", ec="#087c76")
    node(6, 5.3, 3.4, 0.6, "Role Check (RBAC Router)", fc="#fff8eb", ec="#b45309")

    node(2.0, 4.0, 3.1, 0.65, "ROLE_USER (Patient)\nPatient Dashboard & Sidebar", fc="#eef4fb", ec="#176a9a")
    node(6.0, 4.0, 3.1, 0.65, "ROLE_DOCTOR (Doctor)\nDoctor Dashboard & Sidebar", fc="#eaf6f4", ec="#087c76")
    node(10.0, 4.0, 3.1, 0.65, "ROLE_ADMIN (Admin)\nAdmin Governance Panel", fc="#193c4c", ec="#193c4c", tc="white")

    node(2.0, 2.4, 3.2, 1.5, "• 8-Step Report -> DB\n• PDF Upload + AI Analysis\n• Meds (Taken/Skip/Upc)\n• Book Appts & View Visits", fc="#ffffff", ec="#176a9a")
    node(6.0, 2.4, 3.2, 1.5, "• Assigned Appointments\n• Confirm / Reject / Complete\n• Update Visit Notes\n• Profile & Availability", fc="#ffffff", ec="#087c76")
    node(10.0, 2.4, 3.2, 1.5, "• 10 Doctors & 10 Patients\n• All Appointments View\n• RAG Knowledge Ingestion\n• Security Audit Logs", fc="#ffffff", ec="#193c4c")

    node(6.0, 0.7, 7.5, 0.6, "SQLAlchemy AsyncSession -> SQLite / PostgreSQL Database Persistence", fc="#155c73", ec="#155c73", tc="white")

    arrows = [
        ((6, 7.22), (6, 6.75)),
        ((6, 6.15), (6, 5.6)),
        ((4.8, 5.0), (2.0, 4.33)),
        ((6.0, 5.0), (6.0, 4.33)),
        ((7.2, 5.0), (10.0, 4.33)),
        ((2.0, 3.67), (2.0, 3.15)),
        ((6.0, 3.67), (6.0, 3.15)),
        ((10.0, 3.67), (10.0, 3.15)),
        ((2.0, 1.65), (4.5, 1.0)),
        ((6.0, 1.65), (6.0, 1.0)),
        ((10.0, 1.65), (7.5, 1.0)),
    ]
    for (x1, y1), (x2, y2) in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=1.6, color="#547382"))

    plt.tight_layout()
    plt.savefig("report_assets/flowchart_diagram.png", dpi=220)
    plt.close()


if __name__ == "__main__":
    make_usecase_diagram()
    make_flowchart_diagram()
    print("Generated Use Case and Flowchart diagrams.")
