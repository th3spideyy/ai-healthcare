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
    page_title="Medications | MediCare AI",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load Canva-aligned CSS custom stylesheet
css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Enforce authentication
user = require_auth(page_title="Medication Schedule")
first_name = user.get("full_name", "Patient").split()[0]
initials = "".join([p[0] for p in user.get("full_name", "P").split()[:2]]).upper() or "P"

auth_nav_right = (
    f'<div style="display: flex; align-items: center; gap: 10px;">'
    f'<span style="color: #155c73; font-weight: 700; font-size: 0.88rem;">{first_name}</span>'
    f'<div style="width: 32px; height: 32px; border-radius: 50%; background: #d5eee9; color: #08675f; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.85rem;">{initials}</div>'
    f'<a href="/Profile" target="_self" class="canva-nav-link" style="color: #547382; font-size: 0.86rem;">Profile</a>'
    f'</div>'
)

top_navbar_html = (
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
    '</div>'
    '</div>'
)
st.markdown(top_navbar_html, unsafe_allow_html=True)

col_side, col_main = st.columns([1, 4.3], gap="large")

with col_side:
    render_workspace_sidebar("medications", user)

with col_main:
    col_h, col_btn = st.columns([3.8, 1.4])
    with col_h:
        st.markdown(
            '<div style="margin-bottom: 1.4rem;">'
            '<span style="color: #087c76; font-size: 0.78rem; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase;">YOUR ROUTINE</span>'
            '<h1 style="font-size: 2.15rem; font-weight: 800; color: #193648; margin: 0.25rem 0 0.4rem 0; letter-spacing: -0.02em;">Medication manager</h1>'
            '<p style="color: #637d8c; font-size: 1rem; margin: 0;">Track each individual medication independently — Taken, Skip, or Upcoming.</p>'
            '</div>',
            unsafe_allow_html=True
        )

    with col_btn:
        st.markdown("<div style='padding-top: 10px;' class='btn-add-med'>", unsafe_allow_html=True)
        if "show_med_form" not in st.session_state:
            st.session_state["show_med_form"] = False
        if st.button("＋ Add medication", key="btn_add_med_toggle", use_container_width=True):
            st.session_state["show_med_form"] = not st.session_state["show_med_form"]
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # Feedback banner from last action
    if st.session_state.get("med_feedback"):
        st.success(st.session_state.pop("med_feedback"))
    if st.session_state.get("med_error"):
        st.error(st.session_state.pop("med_error"))

    # Clinical Guidance Warning Notice
    st.markdown(
        '<div style="background: #fff8eb; border-left: 4px solid #f59e0b; padding: 12px 18px; border-radius: 8px; margin-bottom: 20px;">'
        '<strong style="color: #b45309; font-size: 0.88rem;">⚠️ Important Clinical Guidance Notice:</strong> '
        '<span style="color: #78350f; font-size: 0.85rem;">Never stop, pause, or adjust the dosage of any prescribed pharmaceutical medication without explicit consultation with your prescribing doctor or qualified healthcare professional.</span>'
        '</div>',
        unsafe_allow_html=True
    )

    # Add Medication Form
    if st.session_state.get("show_med_form", False):
        with st.form("add_med_form", clear_on_submit=True):
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin: 0 0 16px 0;">Add a prescription medication</h3>', unsafe_allow_html=True)
            f_col1, f_col2 = st.columns(2)
            with f_col1:
                med_name = st.text_input("Medication name *", placeholder="e.g. Metformin / Atorvastatin")
                med_dosage = st.text_input("Dosage *", placeholder="e.g. 500 mg / 1 tablet")
                med_time = st.time_input("Scheduled time", datetime.time(9, 0))
                med_doc = st.text_input("Prescribing doctor", placeholder="e.g. Dr. Meera Shah")
            with f_col2:
                med_freq = st.selectbox("Frequency", ["Once daily", "Twice daily", "Three times daily", "As prescribed"])
                med_duration = st.text_input("Duration", placeholder="e.g. 30 days / Ongoing")
                med_start = st.date_input("Start date", datetime.date.today())
                med_instr = st.text_input("Instructions", placeholder="e.g. Take after breakfast with water")

            sub_col1, sub_col2 = st.columns([1, 1])
            with sub_col1:
                submitted_med = st.form_submit_button("Save medication", type="primary", use_container_width=True)
            with sub_col2:
                cancelled_med = st.form_submit_button("Cancel", use_container_width=True)

            if cancelled_med:
                st.session_state["show_med_form"] = False
                st.rerun()

            if submitted_med:
                if not med_name.strip() or not med_dosage.strip():
                    st.error("Medication name and dosage are required.")
                else:
                    res = api_client.create_medication(
                        medication_name=med_name.strip(),
                        dosage=med_dosage.strip(),
                        frequency=med_freq,
                        scheduled_time=med_time.strftime("%I:%M %p"),
                        duration=med_duration.strip() or None,
                        prescribing_doctor=med_doc.strip() or None,
                        start_date=str(med_start),
                        instructions=med_instr.strip() or None,
                        category="Prescription"
                    )
                    if res.get("success"):
                        st.session_state["show_med_form"] = False
                        st.session_state["med_feedback"] = f"Medication '{med_name.strip()}' saved to database."
                        st.rerun()
                    else:
                        st.error(f"Could not save medication: {res.get('message', 'Unknown error')}")

    # Fetch live medications from backend DB
    live_meds_res = api_client.get_medications()
    if not live_meds_res.get("success"):
        st.error(f"Unable to load medications: {live_meds_res.get('message', 'Backend error')}")
        meds = []
    else:
        meds = live_meds_res.get("data") or []

    STATUS_STYLES = {
        "Taken": ("#eaf6f4", "#087c76", "✓ Taken"),
        "Skipped": ("#fef2f2", "#b91c1c", "✕ Skipped"),
        "Upcoming": ("#eef4fb", "#176a9a", "◷ Upcoming"),
    }

    if not meds:
        st.markdown(
            '<div style="background: #FFFFFF; border: 1px dashed #c8dce4; border-radius: 20px; padding: 48px 24px; text-align: center; margin-bottom: 2rem;">'
            '<div style="width: 52px; height: 52px; border-radius: 16px; background: #eaf6f4; color: #087c76; display: inline-flex; align-items: center; justify-content: center; font-size: 1.6rem; margin-bottom: 1rem;">💊</div>'
            '<h3 style="font-size: 1.25rem; font-weight: 800; color: #193648; margin: 0 0 6px 0;">No medications recorded</h3>'
            '<p style="color: #637d8c; font-size: 0.95rem; margin: 0 auto; max-width: 420px;">Click "＋ Add medication" above to record a prescription.</p>'
            '</div>',
            unsafe_allow_html=True
        )
    else:
        # Render each medication as an individual card with its OWN three independent buttons
        for idx, med in enumerate(meds, start=1):
            med_id = med["id"]
            cur_status = med.get("today_status", "Upcoming")
            bg, fg, status_label = STATUS_STYLES.get(cur_status, ("#eef4fb", "#176a9a", "◷ Upcoming"))
            sched_time = med.get("scheduled_time") or "09:00 AM"
            duration = med.get("duration") or "Ongoing"
            doctor = med.get("prescribing_doctor") or "Attending Physician"
            instructions = med.get("instructions") or "Follow physician instructions."
            last_action = str(med.get("last_action_at") or "")[:16].replace("T", " ")

            with st.container(border=True):
                card_top_html = (
                    '<div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 10px; margin-bottom: 10px;">'
                    '<div>'
                    f'<span style="color: #637d8c; font-size: 0.76rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em;">Medication {idx}</span>'
                    f'<h3 style="font-size: 1.25rem; font-weight: 800; color: #193648; margin: 2px 0 4px 0;">{med.get("medication_name")}</h3>'
                    '</div>'
                    f'<span style="background: {bg}; color: {fg}; padding: 5px 14px; border-radius: 16px; font-size: 0.82rem; font-weight: 800;">{status_label}</span>'
                    '</div>'
                    '<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-bottom: 12px; font-size: 0.88rem; color: #4a6873;">'
                    f'<div><strong>Dosage:</strong> {med.get("dosage", "—")}</div>'
                    f'<div><strong>Frequency:</strong> {med.get("frequency", "—")}</div>'
                    f'<div><strong>Scheduled time:</strong> {sched_time}</div>'
                    f'<div><strong>Duration:</strong> {duration}</div>'
                    f'<div><strong>Prescribed by:</strong> {doctor}</div>'
                    f'<div><strong>Start date:</strong> {med.get("start_date", "—")}</div>'
                    '</div>'
                    f'<p style="color: #637d8c; font-size: 0.86rem; margin: 0 0 14px 0;"><strong>Instructions:</strong> {instructions}'
                    + (f' &nbsp;·&nbsp; <span style="color:#087c76;">Last updated: {last_action} UTC</span>' if last_action else '')
                    + '</p>'
                )
                st.markdown(card_top_html, unsafe_allow_html=True)

                # THREE INDEPENDENT ACTION BUTTONS FOR THIS INDIVIDUAL MEDICATION
                b1, b2, b3, b_del = st.columns([1, 1, 1, 0.55])
                with b1:
                    if st.button(
                        "✓ Taken",
                        key=f"med_{med_id}_taken",
                        type="primary" if cur_status == "Taken" else "secondary",
                        use_container_width=True,
                        disabled=(cur_status == "Taken"),
                    ):
                        res = api_client.toggle_dose_status(medication_id=med_id, status="Taken")
                        if res.get("success"):
                            st.session_state["med_feedback"] = f"{med.get('medication_name')} marked as Taken."
                        else:
                            st.session_state["med_error"] = res.get("message", "Failed to update status.")
                        st.rerun()
                with b2:
                    if st.button(
                        "✕ Skip",
                        key=f"med_{med_id}_skip",
                        type="primary" if cur_status == "Skipped" else "secondary",
                        use_container_width=True,
                        disabled=(cur_status == "Skipped"),
                    ):
                        res = api_client.toggle_dose_status(medication_id=med_id, status="Skipped")
                        if res.get("success"):
                            st.session_state["med_feedback"] = f"{med.get('medication_name')} marked as Skipped."
                        else:
                            st.session_state["med_error"] = res.get("message", "Failed to update status.")
                        st.rerun()
                with b3:
                    if st.button(
                        "◷ Upcoming",
                        key=f"med_{med_id}_upcoming",
                        type="primary" if cur_status == "Upcoming" else "secondary",
                        use_container_width=True,
                        disabled=(cur_status == "Upcoming"),
                    ):
                        res = api_client.toggle_dose_status(medication_id=med_id, status="Upcoming")
                        if res.get("success"):
                            st.session_state["med_feedback"] = f"{med.get('medication_name')} marked as Upcoming."
                        else:
                            st.session_state["med_error"] = res.get("message", "Failed to update status.")
                        st.rerun()
                with b_del:
                    if st.button("🗑", key=f"med_{med_id}_delete", help="Remove medication", use_container_width=True):
                        del_res = api_client.delete_medication(med_id)
                        if del_res.get("success"):
                            st.session_state["med_feedback"] = f"Removed {med.get('medication_name')}."
                        else:
                            st.session_state["med_error"] = del_res.get("message", "Delete failed.")
                        st.rerun()

    st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)

    # Medication Activity / History Log from DB
    hist_res = api_client.get_medication_history()
    logs = hist_res.get("data", []) if hist_res.get("success") and hist_res.get("data") else []
    if logs:
        rows_html = ""
        for l in logs[:12]:
            st_val = l.get("status", "Upcoming")
            bg, fg, _ = STATUS_STYLES.get(st_val, ("#eef4fb", "#176a9a", st_val))
            ts = str(l.get("action_timestamp", ""))[:19].replace("T", " ")
            rows_html += (
                '<tr style="border-bottom: 1px solid #edf4f7;">'
                f'<td style="padding: 10px 14px; font-weight: 700; color: #193648;">{l.get("medication_name", "Medication")}</td>'
                f'<td style="padding: 10px 14px; color: #637d8c;">{l.get("scheduled_time") or "—"}</td>'
                f'<td style="padding: 10px 14px; color: #637d8c;">{l.get("log_date", "")}</td>'
                f'<td style="padding: 10px 14px;"><span style="background: {bg}; color: {fg}; padding: 3px 10px; border-radius: 10px; font-weight: 700; font-size: 0.78rem;">{st_val}</span></td>'
                f'<td style="padding: 10px 14px; color: #718a97; font-size: 0.82rem;">{ts} UTC</td>'
                '</tr>'
            )
        st.markdown(
            '<div style="background: #FFFFFF; border: 1px solid #dce9ef; border-radius: 20px; padding: 24px; box-shadow: 0 4px 20px rgba(24, 75, 103, 0.04); overflow-x: auto;">'
            '<h2 style="font-size: 1.2rem; font-weight: 800; color: #193648; margin: 0 0 16px 0;">Medication Adherence History</h2>'
            '<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.88rem;">'
            '<thead><tr style="border-bottom: 1px solid #e5edf0; color: #637d8c;">'
            '<th style="padding: 10px 14px;">Medication</th>'
            '<th style="padding: 10px 14px;">Scheduled</th>'
            '<th style="padding: 10px 14px;">Date</th>'
            '<th style="padding: 10px 14px;">Status</th>'
            '<th style="padding: 10px 14px;">Action Time</th>'
            '</tr></thead>'
            f'<tbody>{rows_html}</tbody>'
            '</table></div>',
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
