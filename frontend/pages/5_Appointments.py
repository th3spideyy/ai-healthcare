import streamlit as st
import os
import sys
import datetime

# Ensure frontend root is in path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from api_client import api_client
from components.auth_guard import require_auth
from components.navbar import render_workspace_sidebar

# Configure page settings
st.set_page_config(
    page_title="Appointments | MediCare AI",
    page_icon="🗓️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load Canva-aligned CSS custom stylesheet
css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Enforce authentication
user = require_auth(page_title="Appointments")
first_name = user.get("full_name", "User").split()[0]
initials = "".join([p[0] for p in user.get("full_name", "U").split()[:2]]).upper() or "U"
role = user.get("role", "ROLE_USER")
is_doctor = role == "ROLE_DOCTOR"

auth_nav_right = (
    f'<div style="display: flex; align-items: center; gap: 10px;">'
    f'<span style="color: #155c73; font-weight: 700; font-size: 0.88rem;">{first_name}</span>'
    f'<div style="width: 32px; height: 32px; border-radius: 50%; background: #d5eee9; color: #08675f; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.85rem;">{initials}</div>'
    f'<a href="/Profile" target="_self" class="canva-nav-link" style="color: #547382; font-size: 0.86rem;">Profile</a>'
    f'</div>'
)
st.markdown(
    '<div style="background: #FFFFFF; border-bottom: 1px solid #dce9ef; padding: 12px 24px; border-radius: 16px; margin-bottom: 2rem; box-shadow: 0 4px 20px rgba(24, 75, 103, 0.04);">'
    '<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px;">'
    '<div style="display: flex; align-items: center; gap: 10px;">'
    '<span class="iconbox" style="margin: 0; width: 38px; height: 38px; font-size: 1.15rem; background: #e8f6f3; color: #087c76;">🩺</span>'
    '<span style="color: #155c73; font-size: 1.35rem; font-weight: 800; letter-spacing: -0.02em;">MediCare AI</span>'
    '</div>'
    '<div style="display: flex; align-items: center; gap: 16px; font-weight: 700; font-size: 0.92rem;">'
    '<a href="/" target="_self" class="canva-nav-link">Home</a>'
    '<a href="/#features" target="_self" class="canva-nav-link">Features</a>'
    '<a href="/Dashboard" target="_self" class="canva-nav-link">Dashboard</a>'
    '<a href="/About" target="_self" class="canva-nav-link">About</a>'
    '<a href="/Contact" target="_self" class="canva-nav-link">Contact</a>'
    '</div>'
    f'{auth_nav_right}'
    '</div></div>',
    unsafe_allow_html=True
)

STATUS_BADGES = {
    "Pending": ("#fff8eb", "#b45309"),
    "Confirmed": ("#eaf6f4", "#087c76"),
    "Completed": ("#eef4fb", "#176a9a"),
    "Cancelled": ("#fef2f2", "#b91c1c"),
    "Rejected": ("#fef2f2", "#9b2c2c"),
    "Scheduled": ("#eaf6f4", "#087c76"),
}

col_side, col_main = st.columns([1, 4.3], gap="large")

with col_side:
    render_workspace_sidebar("appointments", user)

with col_main:
    st.markdown(
        '<div style="margin-bottom: 1.4rem;">'
        '<span style="color: #087c76; font-size: 0.78rem; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase;">CLINICAL SCHEDULING</span>'
        '<h1 style="font-size: 2.15rem; font-weight: 800; color: #193648; margin: 0.25rem 0 0.4rem 0;">'
        + ("Doctor Appointments & Visits" if is_doctor else "Appointments & Doctor Directory")
        + '</h1>'
        '<p style="color: #637d8c; font-size: 1rem; margin: 0;">'
        + ("Review patient appointment requests, confirm/complete visits, and record clinical notes." if is_doctor else "Search specialists, book consultations, manage appointments, and view visit records.")
        + '</p></div>',
        unsafe_allow_html=True
    )

    if st.session_state.get("apt_feedback"):
        st.success(st.session_state.pop("apt_feedback"))
    if st.session_state.get("apt_error"):
        st.error(st.session_state.pop("apt_error"))

    # Fetch live appointments and visits
    appts_res = api_client.get_appointments()
    appts = appts_res.get("data", []) if appts_res.get("success") and appts_res.get("data") else []

    visits_res = api_client.get_visits()
    visits = visits_res.get("data", []) if visits_res.get("success") and visits_res.get("data") else []

    # ==========================================================================
    # DOCTOR VIEW
    # ==========================================================================
    if is_doctor:
        tab_doc_appts, tab_doc_visits = st.tabs(["📅 Assigned Appointments", "🩺 Visit Appointments"])

        with tab_doc_appts:
            if not appts:
                st.info("No appointments assigned to you yet.")
            else:
                for a in appts:
                    st_val = a.get("status", "Pending")
                    bg, fg = STATUS_BADGES.get(st_val, ("#eef4fb", "#176a9a"))
                    dt_str = str(a.get("appointment_datetime", ""))[:16].replace("T", " ")
                    pat_label = a.get("patient_name") or f"Patient #{a.get('user_id')}"
                    with st.container(border=True):
                        st.markdown(
                            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">'
                            f'<div><strong style="font-size:1.1rem; color:#193648;">Patient: {pat_label}</strong>'
                            f'<div style="color:#637d8c; font-size:0.88rem; margin-top:2px;">{dt_str} · {a.get("clinic_name", "")}</div>'
                            f'<div style="color:#4a6873; font-size:0.86rem; margin-top:4px;"><strong>Notes:</strong> {a.get("notes") or "—"}</div></div>'
                            f'<span style="background:{bg}; color:{fg}; padding:4px 14px; border-radius:14px; font-weight:800; font-size:0.82rem;">{st_val}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                        c1, c2, c3, c4 = st.columns(4)
                        with c1:
                            if st_val == "Pending" and st.button("✓ Confirm", key=f"doc_conf_{a['id']}", type="primary", use_container_width=True):
                                res = api_client.update_appointment(a["id"], status="Confirmed")
                                if res.get("success"):
                                    st.session_state["apt_feedback"] = f"Appointment #{a['id']} confirmed."
                                else:
                                    st.session_state["apt_error"] = res.get("message")
                                st.rerun()
                        with c2:
                            if st_val in ("Pending", "Confirmed") and st.button("✔ Complete", key=f"doc_comp_{a['id']}", use_container_width=True):
                                res = api_client.update_appointment(a["id"], status="Completed")
                                if res.get("success"):
                                    st.session_state["apt_feedback"] = f"Appointment #{a['id']} marked as Completed."
                                else:
                                    st.session_state["apt_error"] = res.get("message")
                                st.rerun()
                        with c3:
                            if st_val == "Pending" and st.button("✕ Reject", key=f"doc_rej_{a['id']}", use_container_width=True):
                                res = api_client.update_appointment(a["id"], status="Rejected")
                                if res.get("success"):
                                    st.session_state["apt_feedback"] = f"Appointment #{a['id']} rejected."
                                else:
                                    st.session_state["apt_error"] = res.get("message")
                                st.rerun()
                        with c4:
                            if st_val in ("Pending", "Confirmed") and st.button("Cancel", key=f"doc_can_{a['id']}", use_container_width=True):
                                res = api_client.update_appointment(a["id"], status="Cancelled")
                                if res.get("success"):
                                    st.session_state["apt_feedback"] = f"Appointment #{a['id']} cancelled."
                                else:
                                    st.session_state["apt_error"] = res.get("message")
                                st.rerun()

        with tab_doc_visits:
            if not visits:
                st.info("No Visit Appointment records yet.")
            else:
                for v in visits:
                    v_status = v.get("status", "Scheduled")
                    bg, fg = STATUS_BADGES.get(v_status, ("#eef4fb", "#176a9a"))
                    with st.container(border=True):
                        st.markdown(
                            f'<div style="display:flex; justify-content:space-between; align-items:center;">'
                            f'<div><strong style="font-size:1.08rem; color:#193648;">Visit #{v["id"]} · {v.get("patient_name")}</strong>'
                            f'<div style="color:#637d8c; font-size:0.86rem;">{v.get("visit_date")} · {v.get("visit_time")}</div></div>'
                            f'<span style="background:{bg}; color:{fg}; padding:4px 14px; border-radius:14px; font-weight:800; font-size:0.82rem;">{v_status}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                        with st.form(f"visit_form_{v['id']}"):
                            cc = st.text_input("Chief complaint", value=v.get("chief_complaint") or "")
                            dn = st.text_area("Clinical / Diagnosis notes", value=v.get("diagnosis_notes") or "", height=70)
                            vs_opts = ["Scheduled", "Completed", "Cancelled"]
                            vs = st.selectbox("Visit status", vs_opts, index=vs_opts.index(v_status) if v_status in vs_opts else 0)
                            if st.form_submit_button("Save Visit Record", type="primary"):
                                u_res = api_client.update_visit(
                                    appointment_id=v["appointment_id"],
                                    chief_complaint=cc,
                                    diagnosis_notes=dn,
                                    status=vs,
                                )
                                if u_res.get("success"):
                                    st.session_state["apt_feedback"] = f"Visit #{v['id']} updated."
                                    st.rerun()
                                else:
                                    st.error(u_res.get("message", "Update failed."))

    # ==========================================================================
    # PATIENT VIEW
    # ==========================================================================
    else:
        tab_doctors, tab_appts, tab_visits = st.tabs([
            "👨‍⚕️ Find Doctors & Book",
            "📅 My Appointments",
            "🩺 Visit Appointments"
        ])

        with tab_doctors:
            f_col1, f_col2 = st.columns([2, 1.3])
            with f_col1:
                search_q = st.text_input("Search doctors by name, clinic, or city", placeholder="e.g. Cardiologist, Dr. Meera, Mumbai")
            with f_col2:
                specs = [
                    "All", "General Physician", "Cardiologist", "Dermatologist", "Neurologist",
                    "Orthopedic Specialist", "Pediatrician", "Gynecologist", "ENT Specialist",
                    "Ophthalmologist", "Psychiatrist"
                ]
                spec_filter = st.selectbox("Filter by specialization", specs)

            doc_res = api_client.get_doctors(specialization=spec_filter, search=search_q)
            doctors = doc_res.get("data", []) if doc_res.get("success") and doc_res.get("data") else []

            if not doctors:
                st.info("No doctors matched your search criteria.")
            else:
                for doc in doctors:
                    avail = doc.get("availability") or {"days": ["Mon", "Tue", "Wed", "Thu", "Fri"], "slots": ["09:30", "10:30", "11:30", "14:00", "15:30"]}
                    days_str = ", ".join(avail.get("days", []))
                    slots_list = avail.get("slots", ["10:00", "11:30", "15:00"])
                    with st.container(border=True):
                        st.markdown(
                            f'<div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:10px;">'
                            f'<div>'
                            f'<span style="background:#eaf6f4; color:#087c76; padding:3px 10px; border-radius:10px; font-size:0.76rem; font-weight:800;">{doc.get("specialization")} · {doc.get("doctor_code")}</span>'
                            f'<h3 style="font-size:1.2rem; font-weight:800; color:#193648; margin:6px 0 2px 0;">{doc.get("full_name")}</h3>'
                            f'<p style="color:#637d8c; font-size:0.88rem; margin:0 0 4px 0;">{doc.get("qualification")} · {doc.get("experience_years")} yrs experience</p>'
                            f'<p style="color:#4a6873; font-size:0.86rem; margin:0;">🏥 {doc.get("clinic_name")} ({doc.get("city")}) · 📅 {days_str}</p>'
                            f'</div>'
                            f'<div style="text-align:right;">'
                            f'<div style="font-size:1.15rem; font-weight:800; color:#176a9a;">₹{doc.get("consultation_fee")}</div>'
                            f'<span style="font-size:0.78rem; color:#637d8c;">Consultation Fee</span>'
                            f'</div></div>',
                            unsafe_allow_html=True
                        )
                        if doc.get("bio"):
                            st.caption(doc["bio"])
                        with st.expander(f"📅 Book Appointment with {doc['full_name']}"):
                            with st.form(f"book_doc_{doc['user_id']}"):
                                bc1, bc2 = st.columns(2)
                                with bc1:
                                    b_date = st.date_input("Select Date *", min_value=datetime.date.today(), value=datetime.date.today() + datetime.timedelta(days=1), key=f"bdate_{doc['user_id']}")
                                with bc2:
                                    b_slot = st.selectbox("Select Available Time Slot *", slots_list, key=f"bslot_{doc['user_id']}")
                                b_notes = st.text_input("Reason for visit / Symptoms", placeholder="e.g. Routine wellness consultation", key=f"bnotes_{doc['user_id']}")
                                if st.form_submit_button("Confirm Booking", type="primary", use_container_width=True):
                                    hh, mm = map(int, b_slot.split(":"))
                                    dt_combined = datetime.datetime.combine(b_date, datetime.time(hh, mm), tzinfo=datetime.timezone.utc)
                                    book_res = api_client.create_appointment(
                                        doctor_id=doc["user_id"],
                                        doctor_name=doc["full_name"],
                                        specialty=doc["specialization"],
                                        clinic_name=doc["clinic_name"],
                                        appointment_datetime=dt_combined.isoformat(),
                                        notes=b_notes.strip() or "Scheduled consultation",
                                    )
                                    if book_res.get("success"):
                                        st.session_state["apt_feedback"] = f"Appointment booked with {doc['full_name']} on {b_date} at {b_slot}!"
                                        st.rerun()
                                    else:
                                        st.error(book_res.get("message", "Could not book appointment."))

        with tab_appts:
            upcoming = [a for a in appts if str(a.get("status", "")).lower() in ("pending", "confirmed", "upcoming", "scheduled")]
            past = [a for a in appts if a not in upcoming]

            st.markdown("### Upcoming Appointments")
            if not upcoming:
                st.info("No upcoming appointments scheduled.")
            else:
                for a in upcoming:
                    st_val = a.get("status", "Pending")
                    bg, fg = STATUS_BADGES.get(st_val, ("#fff8eb", "#b45309"))
                    dt_str = str(a.get("appointment_datetime", ""))[:16].replace("T", " ")
                    with st.container(border=True):
                        st.markdown(
                            f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">'
                            f'<div><strong style="font-size:1.12rem; color:#193648;">{a.get("doctor_name")}</strong>'
                            f'<div style="color:#637d8c; font-size:0.88rem;">{a.get("specialty")} · {a.get("clinic_name")}</div>'
                            f'<div style="color:#155c73; font-size:0.88rem; font-weight:700; margin-top:4px;">📅 {dt_str}</div>'
                            f'<div style="color:#637d8c; font-size:0.84rem; margin-top:2px;">{a.get("notes") or ""}</div></div>'
                            f'<span style="background:{bg}; color:{fg}; padding:4px 14px; border-radius:14px; font-weight:800; font-size:0.82rem;">{st_val}</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                        ac1, ac2 = st.columns([1, 2])
                        with ac1:
                            if st.button("✕ Cancel Appointment", key=f"pat_cancel_{a['id']}", use_container_width=True):
                                c_res = api_client.update_appointment(a["id"], status="Cancelled")
                                if c_res.get("success"):
                                    st.session_state["apt_feedback"] = f"Appointment with {a.get('doctor_name')} cancelled."
                                else:
                                    st.session_state["apt_error"] = c_res.get("message")
                                st.rerun()
                        with ac2:
                            with st.expander("↻ Reschedule"):
                                with st.form(f"resched_{a['id']}"):
                                    r_date = st.date_input("New Date", min_value=datetime.date.today(), value=datetime.date.today() + datetime.timedelta(days=2))
                                    r_time = st.time_input("New Time", datetime.time(11, 0))
                                    if st.form_submit_button("Save New Time", type="primary"):
                                        new_dt = datetime.datetime.combine(r_date, r_time, tzinfo=datetime.timezone.utc)
                                        r_res = api_client.update_appointment(a["id"], appointment_datetime=new_dt.isoformat())
                                        if r_res.get("success"):
                                            st.session_state["apt_feedback"] = "Appointment rescheduled."
                                            st.rerun()
                                        else:
                                            st.error(r_res.get("message", "Could not reschedule."))

            st.markdown("### Past & Closed Appointments")
            if not past:
                st.write("No past appointments recorded.")
            else:
                for a in past:
                    st_val = a.get("status", "Completed")
                    bg, fg = STATUS_BADGES.get(st_val, ("#eef4fb", "#176a9a"))
                    dt_str = str(a.get("appointment_datetime", ""))[:16].replace("T", " ")
                    st.markdown(
                        f'<div style="background:#FFFFFF; border:1px solid #dce9ef; border-radius:16px; padding:16px 20px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">'
                        f'<div><strong style="color:#193648;">{a.get("doctor_name")}</strong> ({a.get("specialty")})<div style="color:#637d8c; font-size:0.84rem;">{dt_str}</div></div>'
                        f'<span style="background:{bg}; color:{fg}; padding:4px 12px; border-radius:12px; font-weight:700; font-size:0.8rem;">{st_val}</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

        with tab_visits:
            st.markdown("### Visit Appointments")
            if not visits:
                st.info("No Visit Appointments recorded yet. Book an appointment to create a linked clinical visit.")
            else:
                for v in visits:
                    v_status = v.get("status", "Scheduled")
                    bg, fg = STATUS_BADGES.get(v_status, ("#eaf6f4", "#087c76"))
                    st.markdown(
                        '<div style="background:#FFFFFF; border:1px solid #dce9ef; border-radius:18px; padding:20px 24px; margin-bottom:14px; box-shadow:0 4px 16px rgba(24,75,103,0.04);">'
                        '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:8px;">'
                        f'<div><strong style="font-size:1.1rem; color:#193648;">Visit #{v["id"]} · {v.get("doctor_name")}</strong>'
                        f'<div style="color:#637d8c; font-size:0.86rem;">Patient: {v.get("patient_name")} · Appointment #{v.get("appointment_id")}</div></div>'
                        f'<span style="background:{bg}; color:{fg}; padding:4px 14px; border-radius:14px; font-weight:800; font-size:0.82rem;">{v_status}</span>'
                        '</div>'
                        f'<div style="color:#155c73; font-size:0.88rem; font-weight:700; margin-bottom:6px;">📅 {v.get("visit_date")} at {v.get("visit_time")}</div>'
                        f'<div style="color:#4a6873; font-size:0.86rem;"><strong>Reason / Chief Complaint:</strong> {v.get("chief_complaint") or "—"}</div>'
                        + (f'<div style="color:#087c76; font-size:0.86rem; margin-top:4px;"><strong>Doctor Notes:</strong> {v.get("diagnosis_notes")}</div>' if v.get("diagnosis_notes") else '')
                        + '</div>',
                        unsafe_allow_html=True
                    )

st.markdown("<div style='margin-top: 3.5rem;'></div>", unsafe_allow_html=True)
st.markdown(
    '<div class="canva-footer" style="background: #193c4c; color: #FFFFFF; border-radius: 20px; padding: 2.5rem 2.2rem; margin-top: 2rem;">'
    '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 28px;">'
    '<div><strong style="font-size: 1.25rem; color: #FFFFFF;">✚ MediCare AI</strong>'
    '<p style="color: #FFFFFF !important; font-size: 0.88rem; margin-top: 10px;">A more understandable way to explore everyday health information.</p></div>'
    '<div style="font-size: 0.86rem; color: #FFFFFF;"><p style="color: #FFFFFF !important; margin: 0;">© 2026 MediCare AI · Educational information only.</p></div>'
    '</div></div>',
    unsafe_allow_html=True
)
