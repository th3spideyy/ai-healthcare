import streamlit as st
import os
import sys
import re
import datetime
import requests
from typing import Optional

# Ensure frontend root is in path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from api_client import api_client
from components.auth_guard import require_auth
from components.navbar import render_workspace_sidebar

# Configure page settings
st.set_page_config(
    page_title="Medical Reports | MediCare AI",
    page_icon="📑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load Canva-aligned CSS custom stylesheet
css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "style.css")
if os.path.exists(css_path):
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Enforce authentication
user = require_auth(page_title="Medical Reports")
first_name = user.get("full_name", "Patient").split()[0]
initials = "".join([p[0] for p in user.get("full_name", "P").split()[:2]]).upper() or "P"

st.markdown(
    """<style>
section[data-testid="stSidebar"] { display: none !important; }
.report-card {
    background: #FFFFFF !important;
    border: 1px solid #dce9ef !important;
    border-radius: 20px !important;
    padding: 24px !important;
    box-shadow: 0 4px 20px rgba(24, 75, 103, 0.04) !important;
    margin-bottom: 1.5rem !important;
}
</style>""",
    unsafe_allow_html=True
)

# Top Navbar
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

# Validation Helpers
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
INDIAN_PHONE_RE = re.compile(r"^[6-9]\d{9}$")


def validate_indian_phone(raw: str, label: str = "Phone number") -> Optional[str]:
    val = (raw or "").strip()
    if not val:
        return f"{label} is required."
    if not val.isdigit():
        return f"{label} must contain only digits (10-digit Indian mobile number, no letters or symbols)."
    if len(val) != 10:
        return f"{label} must be exactly 10 digits."
    if not INDIAN_PHONE_RE.match(val):
        return f"{label} must be a valid 10-digit Indian mobile number starting with 6, 7, 8, or 9."
    return None


def validate_step(step: int, form_data: dict) -> list[str]:
    errs = []
    today = datetime.date.today()
    if step == 1:
        name = form_data.get("fullname", "").strip()
        email = form_data.get("email", "").strip()
        phone_err = validate_indian_phone(form_data.get("phone", ""), "Phone number")
        dob = form_data.get("dob")
        height = form_data.get("height", 0)
        weight = form_data.get("weight", 0)
        if len(name) < 2:
            errs.append("Full name is required (at least 2 characters).")
        if not email or not EMAIL_RE.match(email):
            errs.append("Please enter a valid email address.")
        if phone_err:
            errs.append(phone_err)
        if not dob or dob >= today:
            errs.append("Date of birth must be in the past.")
        else:
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 1 or age > 120:
                errs.append("Age calculated from date of birth must be between 1 and 120 years.")
        if height < 50 or height > 250:
            errs.append("Height must be between 50 cm and 250 cm.")
        if weight < 10 or weight > 300:
            errs.append("Weight must be between 10 kg and 300 kg.")

    elif step == 2:
        em_name = form_data.get("em_name", "").strip()
        em_phone_err = validate_indian_phone(form_data.get("em_phone", ""), "Emergency phone number")
        em_alt = form_data.get("em_alt", "").strip()
        if len(em_name) < 2:
            errs.append("Emergency contact name is required.")
        if em_phone_err:
            errs.append(em_phone_err)
        if em_alt:
            alt_err = validate_indian_phone(em_alt, "Alternative phone number")
            if alt_err:
                errs.append(alt_err)

    elif step == 3:
        if form_data.get("has_cond") == "Yes":
            if not form_data.get("cond_list"):
                errs.append("Please select at least one medical condition.")
            cond_date = form_data.get("cond_date")
            if cond_date and cond_date > today:
                errs.append("Date of diagnosis cannot be in the future.")

    elif step == 4:
        if form_data.get("has_all") == "Yes":
            if not form_data.get("all_name", "").strip():
                errs.append("Please specify the allergen name.")
            all_date = form_data.get("all_date")
            if all_date and all_date > today:
                errs.append("Allergy identification date cannot be in the future.")

    elif step == 5:
        if form_data.get("has_med") == "Yes":
            if not form_data.get("med_name", "").strip():
                errs.append("Medication name is required when currently taking medication.")
            if not form_data.get("med_dose", "").strip():
                errs.append("Strength & prescribed dosage is required.")

    elif step == 6:
        slp = form_data.get("slp_hrs", 7)
        water = form_data.get("water", 2.5)
        if slp < 3 or slp > 14:
            errs.append("Average sleep duration must be between 3 and 14 hours.")
        if water < 0.5 or water > 8.0:
            errs.append("Water intake must be between 0.5 and 8.0 litres/day.")

    elif step == 7:
        sys_bp = form_data.get("bp_sys", 120)
        dia_bp = form_data.get("bp_dia", 80)
        hr = form_data.get("hr", 72)
        temp = form_data.get("temp", 36.8)
        spo2 = form_data.get("spo2", 98)
        glu = form_data.get("glu", 95)
        resp = form_data.get("resp", 16)
        if sys_bp < 60 or sys_bp > 260:
            errs.append("Systolic blood pressure must be between 60 and 260 mmHg.")
        if dia_bp < 40 or dia_bp > 160:
            errs.append("Diastolic blood pressure must be between 40 and 160 mmHg.")
        if sys_bp <= dia_bp:
            errs.append("Systolic blood pressure must be greater than Diastolic blood pressure.")
        if hr < 40 or hr > 220:
            errs.append("Heart rate must be between 40 and 220 bpm.")
        if temp < 34.0 or temp > 42.0:
            errs.append("Body temperature must be between 34.0°C and 42.0°C.")
        if spo2 < 70 or spo2 > 100:
            errs.append("Oxygen saturation must be between 70% and 100%.")
        if glu < 40 or glu > 500:
            errs.append("Blood glucose must be between 40 and 500 mg/dL.")
        if resp < 8 or resp > 50:
            errs.append("Respiratory rate must be between 8 and 50 breaths/min.")

    elif step == 8:
        if not form_data.get("c_priv"):
            errs.append("Privacy policy acceptance is required.")
        if not form_data.get("c_terms"):
            errs.append("Terms and conditions acceptance is required.")
        if not form_data.get("c_med"):
            errs.append("Medical information consent is required to save your health report.")

    return errs


# Initialize persistent 8-step form state
if "hr_form" not in st.session_state:
    st.session_state["hr_form"] = {
        "report_title": "Patient Health Profile Report",
        "fullname": user.get("full_name", ""),
        "dob": datetime.date(1996, 5, 14),
        "gender": "Female",
        "blood": "B+",
        "email": user.get("email", ""),
        "phone": "",
        "height": 165.0,
        "weight": 60.0,
        "lang": "English",
        "em_name": "",
        "em_rel": "Parent",
        "em_phone": "",
        "em_alt": "",
        "em_consent": True,
        "has_cond": "No",
        "cond_list": [],
        "cond_date": datetime.date.today() - datetime.timedelta(days=30),
        "cond_status": "Managed",
        "doc_name": "",
        "hosp_name": "",
        "has_surg": "No",
        "has_hosp": "No",
        "hist_notes": "",
        "has_all": "No",
        "all_cats": [],
        "all_name": "",
        "all_react": [],
        "all_sev": "Moderate",
        "all_date": datetime.date.today() - datetime.timedelta(days=30),
        "has_med": "No",
        "med_name": "",
        "med_cat": "Other",
        "med_dose": "",
        "med_freq": "Once daily",
        "med_route": "Oral",
        "med_reason": "",
        "smk": "Never",
        "alc": "Never",
        "act": "Moderate",
        "slp_hrs": 7,
        "slp_qual": "Good",
        "diet": "Vegetarian",
        "water": 2.5,
        "occ": "",
        "stress": "Moderate",
        "bp_sys": 120,
        "bp_dia": 80,
        "hr": 72,
        "temp": 36.8,
        "spo2": 98,
        "glu": 95,
        "resp": 16,
        "c_priv": True,
        "c_terms": True,
        "c_med": True,
        "c_ai": True,
        "c_third": True,
        "c_rep": True,
    }

fd = st.session_state["hr_form"]

col_side, col_main = st.columns([1, 4.3], gap="large")

with col_side:
    render_workspace_sidebar("reports", user)

with col_main:
    st.markdown(
        '<div style="margin-bottom: 1.2rem;">'
        '<span style="color: #087c76; font-size: 0.78rem; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase;">DOCUMENT CLARITY & HEALTH PROFILES</span>'
        '<h1 style="font-size: 2.15rem; font-weight: 800; color: #193648; margin: 0.25rem 0 0.4rem 0; letter-spacing: -0.02em;">Medical report assistant</h1>'
        '<p style="color: #637d8c; font-size: 1rem; margin: 0;">Complete your 8-step Patient Health Report or upload a diagnostic PDF for AI analysis.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.get("hr_save_success"):
        st.success(st.session_state.pop("hr_save_success"))

    # ==========================================================================
    # SECTION A: 8-STEP PATIENT HEALTH REPORT (SAVED TO DATABASE)
    # ==========================================================================
    if "profile_step" not in st.session_state:
        st.session_state["profile_step"] = 1

    curr_step = max(1, min(8, st.session_state["profile_step"]))
    step_pct = int((curr_step / 8) * 100)

    step_titles = {
        1: ("Basic Information", "Enter your basic personal details for clinical context."),
        2: ("Emergency Contact Information", "Designate trusted contacts who can be reached in medical emergencies."),
        3: ("Medical History", "Record existing medical conditions, past surgeries, and hospitalizations."),
        4: ("Known Allergies", "Critical for safe clinical context and counter-indication warnings."),
        5: ("Current Medications", "Record existing prescriptions and dosage schedules."),
        6: ("Lifestyle & Health Habits", "Contextualize health observations with everyday lifestyle habits."),
        7: ("Health Measurements & Vital Signs", "Record baseline vitals with units and clinical context."),
        8: ("Consent, Privacy & Submit Report", "Review authorizations and permanently save your Patient Health Report.")
    }
    step_title, step_desc = step_titles[curr_step]

    st.markdown(
        '<div style="background: #FFFFFF; border: 1px solid #dce9ef; border-radius: 20px; padding: 24px 24px 18px 24px; box-shadow: 0 4px 20px rgba(24, 75, 103, 0.04); margin-bottom: 1.5rem;">'
        '<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; flex-wrap: wrap; gap: 10px;">'
        '<div>'
        '<span style="background: #eaf6f4; color: #087c76; padding: 4px 12px; border-radius: 12px; font-size: 0.76rem; font-weight: 800; letter-spacing: 0.06em; text-transform: uppercase;">8-STEP PATIENT HEALTH REPORT</span>'
        f'<h2 style="font-size: 1.35rem; font-weight: 800; color: #193648; margin: 8px 0 2px 0;">{step_title}</h2>'
        f'<p style="color: #637d8c; font-size: 0.88rem; margin: 0;">{step_desc}</p>'
        '</div>'
        '<div style="text-align: right;">'
        f'<span style="font-size: 0.95rem; font-weight: 800; color: #087c76;">Step {curr_step} of 8</span>'
        f'<span style="font-size: 0.82rem; color: #718a97; margin-left: 8px;">({step_pct}% completed)</span>'
        '</div></div>'
        '<div style="width: 100%; height: 7px; background: #eef5f7; border-radius: 4px; overflow: hidden; margin-top: 10px;">'
        f'<div style="width: {step_pct}%; height: 100%; background: #087c76; border-radius: 4px; transition: width 0.3s ease;"></div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        if curr_step == 1:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">1. Basic Information</h3>', unsafe_allow_html=True)
            fd["report_title"] = st.text_input("Report Title *", value=fd["report_title"], placeholder="e.g. Annual Wellness Health Report")
            b_col1, b_col2 = st.columns(2)
            with b_col1:
                fd["fullname"] = st.text_input("Full name *", value=fd["fullname"], placeholder="e.g. Ananya Sharma")
                fd["dob"] = st.date_input("Date of birth *", value=fd["dob"], max_value=datetime.date.today())
                g_opts = ["Female", "Male", "Non-binary", "Prefer to self-describe", "Prefer not to say"]
                fd["gender"] = st.selectbox("Gender", g_opts, index=g_opts.index(fd["gender"]) if fd["gender"] in g_opts else 0)
                bg_opts = ["Select blood group", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
                fd["blood"] = st.selectbox("Blood group", bg_opts, index=bg_opts.index(fd["blood"]) if fd["blood"] in bg_opts else 0)
            with b_col2:
                fd["email"] = st.text_input("Email address *", value=fd["email"], placeholder="you@example.com")
                fd["phone"] = st.text_input("Indian Phone number * (10 digits)", value=fd["phone"], placeholder="9876543210", max_chars=10)
                h_col, w_col = st.columns(2)
                with h_col:
                    fd["height"] = st.number_input("Height (cm) *", min_value=50.0, max_value=250.0, value=float(fd["height"]))
                with w_col:
                    fd["weight"] = st.number_input("Weight (kg) *", min_value=10.0, max_value=300.0, value=float(fd["weight"]))
                l_opts = ["English", "Hindi", "Bengali", "Telugu", "Marathi", "Tamil", "Gujarati", "Other"]
                fd["lang"] = st.selectbox("Preferred language *", l_opts, index=l_opts.index(fd["lang"]) if fd["lang"] in l_opts else 0)

        elif curr_step == 2:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">2. Emergency Contact Information</h3>', unsafe_allow_html=True)
            e_col1, e_col2 = st.columns(2)
            with e_col1:
                fd["em_name"] = st.text_input("Emergency contact name *", value=fd["em_name"], placeholder="Primary emergency contact")
                rel_opts = ["Spouse", "Parent", "Sibling", "Child", "Guardian", "Friend", "Other"]
                fd["em_rel"] = st.selectbox("Relationship *", rel_opts, index=rel_opts.index(fd["em_rel"]) if fd["em_rel"] in rel_opts else 0)
            with e_col2:
                fd["em_phone"] = st.text_input("Emergency phone number * (10 digits)", value=fd["em_phone"], placeholder="9876543210", max_chars=10)
                fd["em_alt"] = st.text_input("Alternative phone number (optional)", value=fd["em_alt"], placeholder="Optional 10-digit number", max_chars=10)
            fd["em_consent"] = st.checkbox("Emergency contact consent: I authorize MediCare AI to display this contact in emergencies", value=fd["em_consent"])

        elif curr_step == 3:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">3. Medical History</h3>', unsafe_allow_html=True)
            fd["has_cond"] = st.radio("Do you have any existing medical conditions?", ["Yes", "No"], horizontal=True, index=0 if fd["has_cond"] == "Yes" else 1)
            if fd["has_cond"] == "Yes":
                cond_opts = ["Diabetes", "Hypertension", "Heart disease", "Asthma", "Thyroid disorders", "Kidney disease", "Liver disease", "Arthritis", "Epilepsy", "Cancer", "PCOS", "Other"]
                fd["cond_list"] = st.multiselect("Medical condition(s) *", cond_opts, default=[c for c in fd["cond_list"] if c in cond_opts])
                m_c1, m_c2 = st.columns(2)
                with m_c1:
                    fd["cond_date"] = st.date_input("Date of diagnosis", value=fd["cond_date"], max_value=datetime.date.today())
                    st_opts = ["Active", "Managed", "Resolved"]
                    fd["cond_status"] = st.selectbox("Current condition status", st_opts, index=st_opts.index(fd["cond_status"]) if fd["cond_status"] in st_opts else 0)
                with m_c2:
                    fd["doc_name"] = st.text_input("Treating doctor's name", value=fd["doc_name"], placeholder="Doctor name")
                    fd["hosp_name"] = st.text_input("Hospital or clinic name", value=fd["hosp_name"], placeholder="Clinic / Hospital name")
            s_c1, s_c2 = st.columns(2)
            with s_c1:
                fd["has_surg"] = st.radio("Previous surgeries?", ["No", "Yes"], horizontal=True, index=0 if fd["has_surg"] == "No" else 1)
            with s_c2:
                fd["has_hosp"] = st.radio("Previous hospitalizations?", ["No", "Yes"], horizontal=True, index=0 if fd["has_hosp"] == "No" else 1)
            fd["hist_notes"] = st.text_area("Additional medical history / Family history notes", value=fd["hist_notes"], placeholder="Optional details...", height=75)

        elif curr_step == 4:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">4. Known Allergies</h3>', unsafe_allow_html=True)
            all_r_opts = ["Yes", "No", "Unknown"]
            fd["has_all"] = st.radio("Do you have any known allergies?", all_r_opts, horizontal=True, index=all_r_opts.index(fd["has_all"]) if fd["has_all"] in all_r_opts else 1)
            if fd["has_all"] == "Yes":
                cat_opts = ["Medication allergies", "Food allergies", "Pollen allergies", "Dust allergies", "Insect allergies", "Latex allergies", "Skin allergies", "Other allergies"]
                fd["all_cats"] = st.multiselect("Allergy category", cat_opts, default=[c for c in fd["all_cats"] if c in cat_opts])
                a_c1, a_c2 = st.columns(2)
                with a_c1:
                    fd["all_name"] = st.text_input("Specific allergen name *", value=fd["all_name"], placeholder="e.g. Penicillin, Peanuts")
                    react_opts = ["Rash / Hives", "Swelling", "Anaphylaxis", "Breathing difficulty", "Nausea", "Dizziness", "Other"]
                    fd["all_react"] = st.multiselect("Reaction experienced", react_opts, default=[r for r in fd["all_react"] if r in react_opts])
                with a_c2:
                    sev_opts = ["Mild", "Moderate", "Severe"]
                    fd["all_sev"] = st.selectbox("Severity", sev_opts, index=sev_opts.index(fd["all_sev"]) if fd["all_sev"] in sev_opts else 1)
                    fd["all_date"] = st.date_input("Date identified", value=fd["all_date"], max_value=datetime.date.today())

        elif curr_step == 5:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">5. Current Medications</h3>', unsafe_allow_html=True)
            fd["has_med"] = st.radio("Are you currently taking medication?", ["Yes", "No"], horizontal=True, index=0 if fd["has_med"] == "Yes" else 1)
            if fd["has_med"] == "Yes":
                med_c1, med_c2 = st.columns(2)
                with med_c1:
                    fd["med_name"] = st.text_input("Medication name *", value=fd["med_name"], placeholder="e.g. Metformin")
                    mc_opts = ["Inhaler / Respiratory", "Blood pressure", "Antibiotic", "Analgesic", "Endocrine", "Vitamin / Supplement", "Other"]
                    fd["med_cat"] = st.selectbox("Medication category", mc_opts, index=mc_opts.index(fd["med_cat"]) if fd["med_cat"] in mc_opts else 0)
                    fd["med_dose"] = st.text_input("Strength & Prescribed dosage *", value=fd["med_dose"], placeholder="e.g. 500 mg")
                with med_c2:
                    mf_opts = ["Once daily", "Twice daily", "Three times daily", "Weekly", "As prescribed", "Other"]
                    fd["med_freq"] = st.selectbox("Frequency", mf_opts, index=mf_opts.index(fd["med_freq"]) if fd["med_freq"] in mf_opts else 0)
                    mr_opts = ["Oral", "Inhalation", "Sublingual", "Topical", "Subcutaneous", "Other"]
                    fd["med_route"] = st.selectbox("Route of administration", mr_opts, index=mr_opts.index(fd["med_route"]) if fd["med_route"] in mr_opts else 0)
                    fd["med_reason"] = st.text_input("Prescribing doctor & reason", value=fd["med_reason"], placeholder="Prescribing doctor & reason")

        elif curr_step == 6:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">6. Lifestyle and Health Habits</h3>', unsafe_allow_html=True)
            l_c1, l_c2 = st.columns(2)
            with l_c1:
                smk_opts = ["Never", "Former", "Current"]
                fd["smk"] = st.selectbox("Smoking habits", smk_opts, index=smk_opts.index(fd["smk"]) if fd["smk"] in smk_opts else 0)
                alc_opts = ["Never", "Occasionally", "Frequently"]
                fd["alc"] = st.selectbox("Alcohol consumption", alc_opts, index=alc_opts.index(fd["alc"]) if fd["alc"] in alc_opts else 0)
                act_opts = ["Low", "Moderate", "High"]
                fd["act"] = st.selectbox("Physical activity level", act_opts, index=act_opts.index(fd["act"]) if fd["act"] in act_opts else 1)
                fd["slp_hrs"] = st.number_input("Average sleep duration (hours)", min_value=3, max_value=14, value=int(fd["slp_hrs"]))
                sq_opts = ["Good", "Average", "Poor"]
                fd["slp_qual"] = st.selectbox("Sleep quality", sq_opts, index=sq_opts.index(fd["slp_qual"]) if fd["slp_qual"] in sq_opts else 0)
            with l_c2:
                diet_opts = ["Vegetarian", "Vegan", "Non-vegetarian", "Other"]
                fd["diet"] = st.selectbox("Dietary preference", diet_opts, index=diet_opts.index(fd["diet"]) if fd["diet"] in diet_opts else 0)
                fd["water"] = st.number_input("Water intake (litres/day)", min_value=0.5, max_value=8.0, value=float(fd["water"]), step=0.5)
                fd["occ"] = st.text_input("Occupation", value=fd["occ"], placeholder="e.g. Software Engineer")
                str_opts = ["Low", "Moderate", "High"]
                fd["stress"] = st.selectbox("Stress level", str_opts, index=str_opts.index(fd["stress"]) if fd["stress"] in str_opts else 1)

        elif curr_step == 7:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">7. Health Measurements and Vital Signs</h3>', unsafe_allow_html=True)
            v_c1, v_c2 = st.columns(2)
            with v_c1:
                bp_c1, bp_c2 = st.columns(2)
                with bp_c1:
                    fd["bp_sys"] = st.number_input("Systolic BP (mmHg) *", min_value=60, max_value=260, value=int(fd["bp_sys"]))
                with bp_c2:
                    fd["bp_dia"] = st.number_input("Diastolic BP (mmHg) *", min_value=40, max_value=160, value=int(fd["bp_dia"]))
                fd["hr"] = st.number_input("Heart rate (Beats/minute) *", min_value=40, max_value=220, value=int(fd["hr"]))
                fd["temp"] = st.number_input("Body temperature (°C) *", min_value=34.0, max_value=42.0, value=float(fd["temp"]), step=0.1)
            with v_c2:
                fd["spo2"] = st.number_input("Oxygen saturation (% SpO2) *", min_value=70, max_value=100, value=int(fd["spo2"]))
                fd["glu"] = st.number_input("Blood glucose (mg/dL) *", min_value=40, max_value=500, value=int(fd["glu"]))
                fd["resp"] = st.number_input("Respiratory rate (Breaths/min) *", min_value=8, max_value=50, value=int(fd["resp"]))

        elif curr_step == 8:
            st.markdown('<h3 style="font-size: 1.15rem; font-weight: 800; color: #193648; margin-bottom: 12px;">8. Consent, Privacy & Submit Report</h3>', unsafe_allow_html=True)
            st.info(f"Ready to save report for **{fd['fullname']}** (`{fd['email']}`, Phone: `{fd['phone'] or 'Not set'}` · BP: `{fd['bp_sys']}/{fd['bp_dia']} mmHg`).")
            fd["c_priv"] = st.checkbox("Privacy policy acceptance: I acknowledge the MediCare AI data handling policy *", value=fd["c_priv"])
            fd["c_terms"] = st.checkbox("Terms and conditions acceptance: I accept the platform terms of use *", value=fd["c_terms"])
            fd["c_med"] = st.checkbox("Medical information consent: I consent to saving my health report *", value=fd["c_med"])
            fd["c_ai"] = st.checkbox("AI processing consent: I authorize AI explanations of my records", value=fd["c_ai"])
            fd["c_third"] = st.checkbox("Third-party data sharing consent: De-identified clinical terms only", value=fd["c_third"])
            fd["c_rep"] = st.checkbox("Report upload consent: I authorize structured lab value extraction", value=fd["c_rep"])

        # Step Navigation Buttons
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        col_prev, col_spacer, col_next = st.columns([1.2, 2.2, 1.4])
        with col_prev:
            if curr_step > 1:
                if st.button("← Previous", key="btn_step_prev", use_container_width=True):
                    st.session_state["profile_step"] = curr_step - 1
                    st.rerun()
        with col_next:
            if curr_step < 8:
                if st.button("Next →", key="btn_step_next", type="primary", use_container_width=True):
                    errors = validate_step(curr_step, fd)
                    if errors:
                        for err in errors:
                            st.error(err)
                    else:
                        st.session_state["profile_step"] = curr_step + 1
                        st.rerun()
            else:
                is_saving = st.session_state.get("saving_health_report", False)
                if st.button("Submit & Save Report ✓", key="btn_step_submit", type="primary", use_container_width=True, disabled=is_saving):
                    errors = validate_step(8, fd)
                    # Also re-validate Step 1 critical fields
                    errors.extend(validate_step(1, fd))
                    if errors:
                        for err in errors:
                            st.error(err)
                    else:
                        st.session_state["saving_health_report"] = True
                        payload = {
                            "report_title": fd["report_title"].strip() or "Patient Health Profile Report",
                            "patient_name": fd["fullname"].strip(),
                            "patient_email": fd["email"].strip(),
                            "patient_phone": fd["phone"].strip(),
                            "step_1_basic": {
                                "full_name": fd["fullname"].strip(),
                                "dob": str(fd["dob"]),
                                "gender": fd["gender"],
                                "blood_group": fd["blood"],
                                "email": fd["email"].strip(),
                                "phone": fd["phone"].strip(),
                                "height_cm": fd["height"],
                                "weight_kg": fd["weight"],
                                "language": fd["lang"],
                            },
                            "step_2_emergency": {
                                "contact_name": fd["em_name"].strip(),
                                "relationship": fd["em_rel"],
                                "phone": fd["em_phone"].strip(),
                                "alt_phone": fd["em_alt"].strip(),
                                "consent": fd["em_consent"],
                            },
                            "step_3_medical_history": {
                                "has_conditions": fd["has_cond"],
                                "conditions": fd["cond_list"],
                                "diagnosis_date": str(fd["cond_date"]),
                                "status": fd["cond_status"],
                                "doctor": fd["doc_name"].strip(),
                                "hospital": fd["hosp_name"].strip(),
                                "previous_surgeries": fd["has_surg"],
                                "previous_hospitalizations": fd["has_hosp"],
                                "notes": fd["hist_notes"].strip(),
                            },
                            "step_4_allergies": {
                                "has_allergies": fd["has_all"],
                                "categories": fd["all_cats"],
                                "allergen": fd["all_name"].strip(),
                                "reactions": fd["all_react"],
                                "severity": fd["all_sev"],
                                "date_identified": str(fd["all_date"]),
                            },
                            "step_5_medications": {
                                "taking_medications": fd["has_med"],
                                "medication_name": fd["med_name"].strip(),
                                "category": fd["med_cat"],
                                "dosage": fd["med_dose"].strip(),
                                "frequency": fd["med_freq"],
                                "route": fd["med_route"],
                                "reason": fd["med_reason"].strip(),
                            },
                            "step_6_lifestyle": {
                                "smoking": fd["smk"],
                                "alcohol": fd["alc"],
                                "activity": fd["act"],
                                "sleep_hours": fd["slp_hrs"],
                                "sleep_quality": fd["slp_qual"],
                                "diet": fd["diet"],
                                "water_litres": fd["water"],
                                "occupation": fd["occ"].strip(),
                                "stress": fd["stress"],
                            },
                            "step_7_vitals": {
                                "bp": f"{fd['bp_sys']}/{fd['bp_dia']} mmHg",
                                "bp_systolic": fd["bp_sys"],
                                "bp_diastolic": fd["bp_dia"],
                                "heart_rate_bpm": fd["hr"],
                                "temperature_c": fd["temp"],
                                "spo2_percent": fd["spo2"],
                                "blood_glucose_mg_dl": fd["glu"],
                                "respiratory_rate": fd["resp"],
                            },
                            "step_8_consent": {
                                "privacy": fd["c_priv"],
                                "terms": fd["c_terms"],
                                "medical": fd["c_med"],
                                "ai": fd["c_ai"],
                                "third_party": fd["c_third"],
                                "report_upload": fd["c_rep"],
                            },
                        }
                        with st.spinner("Saving your 8-step Patient Health Report to the database..."):
                            save_res = api_client.save_patient_health_report(payload)
                        st.session_state["saving_health_report"] = False
                        if save_res.get("success") and save_res.get("data"):
                            st.session_state["last_saved_health_report"] = save_res["data"]
                            st.session_state["hr_save_success"] = "Patient Health Report saved permanently to the database!"
                            st.session_state["profile_step"] = 1
                            st.rerun()
                        else:
                            st.error(f"Failed to save report: {save_res.get('message', 'Unknown error')}")

    # Show Saved 8-Step Patient Health Reports from DB
    saved_hr_res = api_client.get_patient_health_reports()
    saved_hrs = saved_hr_res.get("data", []) if saved_hr_res.get("success") and saved_hr_res.get("data") else []
    if saved_hrs:
        with st.container(border=True):
            st.markdown('<h2 style="font-size: 1.2rem; font-weight: 800; color: #193648; margin: 0 0 12px 0;">Saved 8-Step Patient Health Reports</h2>', unsafe_allow_html=True)
            for hr in saved_hrs:
                v = hr.get("step_7_vitals") or {}
                b = hr.get("step_1_basic") or {}
                created_str = str(hr.get("created_at", ""))[:16].replace("T", " ")
                with st.expander(f"📋 {hr.get('report_title')} — {hr.get('patient_name')} ({created_str} UTC)", expanded=(hr == saved_hrs[0] and st.session_state.get("last_saved_health_report") is not None)):
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.write(f"**Patient:** {hr.get('patient_name')}")
                        st.write(f"**Email:** {hr.get('patient_email')}")
                        st.write(f"**Phone:** {hr.get('patient_phone') or '—'}")
                    with c2:
                        st.write(f"**Blood Group:** {b.get('blood_group', '—')}")
                        st.write(f"**Height / Weight:** {b.get('height_cm', '—')} cm / {b.get('weight_kg', '—')} kg")
                        st.write(f"**BP:** {v.get('bp', '—')}")
                    with c3:
                        st.write(f"**Heart Rate:** {v.get('heart_rate_bpm', '—')} bpm")
                        st.write(f"**SpO2:** {v.get('spo2_percent', '—')}%")
                        st.write(f"**Glucose:** {v.get('blood_glucose_mg_dl', '—')} mg/dL")
                    if st.button("🗑 Delete Report", key=f"del_hr_{hr['id']}"):
                        d_res = api_client.delete_patient_health_report(hr["id"])
                        if d_res.get("success"):
                            st.rerun()

    st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)

    # ==========================================================================
    # SECTION B: PDF MEDICAL REPORT UPLOAD & ANALYSIS
    # ==========================================================================
    st.markdown(
        '<div style="background: #f7fbfb; border: 1.5px dashed #9fd2c7; border-radius: 20px; padding: 28px 24px; text-align: center; margin-bottom: 1.5rem;">'
        '<h2 style="font-size: 1.25rem; font-weight: 800; color: #193648; margin: 0 0 4px 0;">Drop a PDF here, or choose a file</h2>'
        '<p style="color: #718a97; font-size: 0.85rem; margin: 0;">PDF only · max 10 MB (Blood tests, Thyroid, Lipid profile, Prescriptions)</p>'
        '</div>',
        unsafe_allow_html=True
    )
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")

    if uploaded_file is not None:
        u_col1, u_col2 = st.columns([0.65, 0.35])
        with u_col1:
            st.markdown(f'<p style="color: #087c76; font-weight: 700; margin: 8px 0; font-size: 0.92rem;">Selected: <strong>{uploaded_file.name}</strong> ({uploaded_file.size / 1024:.1f} KB)</p>', unsafe_allow_html=True)
        with u_col2:
            if st.button("⚡ Extract & Analyze Report", type="primary", use_container_width=True):
                with st.spinner("Extracting text & analyzing medical report..."):
                    res = api_client.upload_report(
                        file_bytes=uploaded_file.getvalue(),
                        filename=uploaded_file.name,
                        report_title=uploaded_file.name.replace(".pdf", "")
                    )
                if res.get("success") and res.get("data"):
                    st.session_state["analyzed_report"] = res.get("data")
                    st.session_state["viewed_pdf_report_id"] = res["data"].get("report_id")
                    st.session_state["viewed_pdf_bytes"] = uploaded_file.getvalue()
                    st.session_state["viewed_pdf_name"] = uploaded_file.name
                    st.success("Report successfully analyzed and saved!")
                    st.rerun()
                else:
                    st.error(f"Analysis failed: {res.get('message', 'Unable to parse PDF.')}")

    # Fetch live uploaded PDF reports from DB
    live_reports = []
    res_list = api_client.get_reports()
    if res_list.get("success") and res_list.get("data"):
        live_reports = res_list["data"]

    active_report = st.session_state.get("analyzed_report")
    if not active_report and live_reports:
        det_res = api_client.get_report_detail(live_reports[0]["id"])
        if det_res.get("success") and det_res.get("data"):
            active_report = det_res["data"]

    def _fetch_report_file(report_id: int) -> dict:
        if hasattr(api_client, "get_report_file"):
            return api_client.get_report_file(report_id)
        try:
            resp = requests.get(
                f"{api_client.base_url}/reports/{report_id}/file",
                headers=api_client._get_headers(),
                timeout=api_client.timeout,
            )
            if resp.status_code == 200:
                return {"success": True, "data": resp.content}
            return {"success": False, "message": resp.text}
        except Exception as e:
            return {"success": False, "message": str(e)}

    col_hist, col_sum = st.columns([1, 1], gap="medium")
    with col_hist:
        with st.container(border=True):
            st.markdown('<h2 style="font-size: 1.18rem; font-weight: 800; color: #193648; margin: 0 0 12px 0;">Uploaded PDF reports</h2>', unsafe_allow_html=True)
            if live_reports:
                for r in live_reports[:6]:
                    rc1, rc2 = st.columns([3, 1])
                    with rc1:
                        st.write(f"📄 **{r.get('file_name')}** ({str(r.get('uploaded_at', ''))[:10]})")
                    with rc2:
                        if st.button("View", key=f"view_rep_{r['id']}", use_container_width=True):
                            d_res = api_client.get_report_detail(r["id"])
                            if d_res.get("success") and d_res.get("data"):
                                st.session_state["analyzed_report"] = d_res["data"]
                                f_res = _fetch_report_file(r["id"])
                                st.session_state["viewed_pdf_report_id"] = r["id"]
                                st.session_state["viewed_pdf_bytes"] = f_res.get("data") if f_res.get("success") else None
                                st.session_state["viewed_pdf_name"] = r.get("file_name") or f"report_{r['id']}.pdf"
                                st.rerun()
            else:
                st.info("No PDF reports uploaded yet. Upload a diagnostic PDF above to analyze values.")

    with col_sum:
        with st.container(border=True):
            st.markdown('<h2 style="font-size: 1.18rem; font-weight: 800; color: #193648; margin: 0 0 10px 0;">PDF Extraction Status</h2>', unsafe_allow_html=True)
            if active_report:
                st.write(f"**Active Report:** {active_report.get('file_name')}")
                st.write(f"**Report Type:** {active_report.get('report_type', 'Diagnostic Panel')}")
                st.write(f"**Extracted Parameters:** {len(active_report.get('parsed_parameters') or [])}")
            else:
                st.write("Upload a diagnostic PDF report above to view extracted lab parameters and AI interpretation below.")

    # Inline PDF Viewer for the active uploaded report
    if active_report:
        active_rep_id = active_report.get("report_id") or active_report.get("id")
        if active_rep_id and (st.session_state.get("viewed_pdf_report_id") != active_rep_id or not st.session_state.get("viewed_pdf_bytes")):
            f_res = _fetch_report_file(active_rep_id)
            if f_res.get("success"):
                st.session_state["viewed_pdf_report_id"] = active_rep_id
                st.session_state["viewed_pdf_bytes"] = f_res.get("data")
            else:
                st.session_state["viewed_pdf_bytes"] = None
            st.session_state["viewed_pdf_name"] = active_report.get("file_name") or f"report_{active_rep_id}.pdf"

        pdf_bytes = st.session_state.get("viewed_pdf_bytes")
        pdf_name = st.session_state.get("viewed_pdf_name") or active_report.get("file_name") or "report.pdf"
        with st.expander(f"📄 View Original Uploaded PDF — {pdf_name}", expanded=True):
            if pdf_bytes:
                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=pdf_name,
                    mime="application/pdf",
                    key=f"dl_pdf_{active_rep_id or 'active'}",
                )
                st.pdf(pdf_bytes, height=600)
            else:
                st.info("Original PDF file is not stored on disk for this older/sample record, though its extracted lab values and AI summary are shown below.")

    # Laboratory Results Table
    params_to_show = (active_report.get("parsed_parameters") or []) if active_report else []
    if params_to_show:
        table_rows = ""
        for p in params_to_show:
            status_val = p.get("status", "Normal")
            if status_val in ("Elevated", "High", "Outside Reference Range"):
                badge_html = f'<span style="background: #fdf2e9; color: #b75e18; padding: 3px 10px; border-radius: 12px; font-weight: 700; font-size: 0.78rem;">{status_val}</span>'
            elif status_val == "Low":
                badge_html = '<span style="background: #eef2fa; color: #2e5aac; padding: 3px 10px; border-radius: 12px; font-weight: 700; font-size: 0.78rem;">Low</span>'
            elif status_val == "Unable to Interpret":
                badge_html = '<span style="background: #f1f5f9; color: #475569; padding: 3px 10px; border-radius: 12px; font-weight: 700; font-size: 0.78rem;">Unable to Interpret</span>'
            else:
                badge_html = '<span style="background: #eaf6f4; color: #087c76; padding: 3px 10px; border-radius: 12px; font-weight: 700; font-size: 0.78rem;">Normal</span>'

            table_rows += (
                '<tr style="border-bottom: 1px solid #f0f4f7;">'
                f'<td style="padding: 12px 14px; font-weight: 600; color: #193648;">{p.get("test_name", "Test")}</td>'
                f'<td style="padding: 12px 14px; font-weight: 800; color: #193648;">{p.get("observed_value", "—")}</td>'
                f'<td style="padding: 12px 14px; color: #637d8c;">{p.get("reference_range", "Not provided")}</td>'
                f'<td style="padding: 12px 14px; color: #637d8c;">{p.get("unit", "")}</td>'
                f'<td style="padding: 12px 14px;">{badge_html}</td>'
                f'<td style="padding: 12px 14px; color: #087c76; font-size: 0.85rem;">{p.get("explanation", "")}</td>'
                '</tr>'
            )
        st.markdown(
            '<div style="background: #FFFFFF; border: 1px solid #dce9ef; border-radius: 20px; padding: 24px; box-shadow: 0 4px 20px rgba(24, 75, 103, 0.04); margin-bottom: 1.8rem; overflow-x: auto;">'
            '<h2 style="font-size: 1.25rem; font-weight: 800; color: #193648; margin: 0 0 16px 0;">Laboratory results</h2>'
            '<table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.9rem;">'
            '<thead><tr style="border-bottom: 1px solid #eef3f6; color: #4a6873;">'
            '<th style="padding: 10px 14px;">Test</th><th style="padding: 10px 14px;">Reported value</th>'
            '<th style="padding: 10px 14px;">Reference range</th><th style="padding: 10px 14px;">Unit</th>'
            '<th style="padding: 10px 14px;">Status</th><th style="padding: 10px 14px;">Explanation</th>'
            '</tr></thead>'
            f'<tbody>{table_rows}</tbody></table></div>',
            unsafe_allow_html=True
        )

    # ==========================================================================
    # SECTION C: WHAT AI ANALYZED FROM THIS PATIENT REPORT
    # ==========================================================================
    st.markdown(
        '<div style="background: #FFFFFF; border: 1px solid #cce7e2; border-radius: 22px; padding: 26px 28px; box-shadow: 0 6px 24px rgba(8, 124, 118, 0.06); margin-top: 1.5rem;">'
        '<span style="background: #eaf6f4; color: #087c76; padding: 4px 12px; border-radius: 12px; font-size: 0.76rem; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;">AI CLINICAL INTERPRETATION</span>'
        '<h1 style="font-size: 1.65rem; font-weight: 800; color: #193648; margin: 8px 0 6px 0;">What AI Analyzed From This Patient Report</h1>',
        unsafe_allow_html=True
    )

    if not active_report:
        st.info("Upload and analyze a PDF medical report above to see the AI's structured interpretation here.")
    else:
        structured = active_report.get("ai_analysis_structured") or {}
        summary_text = structured.get("report_summary") or active_report.get("ai_summary") or "No summary available."
        important_findings = structured.get("important_findings") or []
        attention_vals = structured.get("values_requiring_attention") or [
            p for p in params_to_show if p.get("status") in ("Elevated", "High", "Low", "Outside Reference Range")
        ]
        normal_vals = structured.get("normal_findings") or [
            p for p in params_to_show if p.get("status") == "Normal"
        ]
        concerns = structured.get("possible_health_concerns") or []
        trends = structured.get("relevant_trends") or []
        terminology = structured.get("terminology_explanations") or []
        questions = structured.get("questions_for_doctor") or active_report.get("doctor_discussion_points") or []
        next_steps = structured.get("suggested_next_steps") or [
            "Discuss these results with your treating physician.",
            "Do not change any prescribed medications without medical advice."
        ]
        disclaimer = structured.get("disclaimer") or (
            "Important Disclaimer: This AI analysis is strictly informational and educational. "
            "It is NOT a medical diagnosis and does not replace consultation with a qualified healthcare professional."
        )

        st.markdown("### Report Summary")
        st.write(summary_text)

        if important_findings:
            st.markdown("### Important Findings")
            for item in important_findings:
                st.markdown(f"- {item}")

        c_att, c_norm = st.columns(2, gap="medium")
        with c_att:
            st.markdown("### Values Requiring Attention")
            if attention_vals:
                for p in attention_vals:
                    st.warning(f"**{p.get('test_name')}**: {p.get('observed_value')} {p.get('unit', '')} *(Status: {p.get('status')}; Ref: {p.get('reference_range', 'N/A')})*")
            else:
                st.success("No out-of-range values detected among matched parameters.")

        with c_norm:
            st.markdown("### Normal Findings")
            if normal_vals:
                for p in normal_vals:
                    st.markdown(f"- **{p.get('test_name')}**: {p.get('observed_value')} {p.get('unit', '')} *(Ref: {p.get('reference_range', 'N/A')})*")
            else:
                st.write("No normal-range biomarkers matched in this document.")

        if concerns or trends:
            st.markdown("### Possible Health Concerns & Relevant Trends")
            for c in concerns:
                st.markdown(f"- {c}")
            for t in trends:
                st.markdown(f"- {t}")

        if terminology:
            st.markdown("### Explanation")
            for term in terminology:
                st.markdown(f"- **{term.get('term')}**: {term.get('explanation')}")

        c_q, c_ns = st.columns(2, gap="medium")
        with c_q:
            st.markdown("### Questions for Your Doctor")
            for q in questions:
                st.markdown(f"- {q}")
        with c_ns:
            st.markdown("### Suggested Next Steps")
            for ns in next_steps:
                st.markdown(f"- {ns}")

        st.markdown("### Important Disclaimer")
        st.info(disclaimer)

    st.markdown('</div>', unsafe_allow_html=True)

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
