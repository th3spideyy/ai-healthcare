"""
Comprehensive End-to-End Tests for All New & Repaired Features:
- Admin (admin/admin123), 10 Doctors, 10 Patients seeding & login
- RBAC protection (Patients & Doctors blocked from Admin APIs)
- 8-Step Patient Health Report persistence & retrieval
- 3 Independent Medication buttons (Taken, Skipped, Upcoming) & History
- Patient-Doctor Appointment booking, slot conflict, Confirm/Complete, & Visit records
- Corrupted PDF rejection & structured AI analysis fields
"""

import io
import asyncio
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.core.rate_limiter import rate_limiter
from backend.db.init_db import seed_data
from backend.tests.conftest import TestingSessionLocal


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    rate_limiter._clients.clear()
    rate_limiter._login_attempts.clear()
    yield


@pytest.fixture(scope="module")
def seeded_client():
    async def _seed():
        async with TestingSessionLocal() as session:
            await seed_data(session)

    asyncio.run(_seed())
    with TestClient(app) as c:
        yield c


def _login(client: TestClient, identifier: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": identifier, "password": password})
    assert res.status_code == 200, f"Login failed for {identifier}: {res.text}"
    token = res.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_admin_doctor_patient_login_and_rbac(seeded_client: TestClient):
    # 1. Admin login with username 'admin' and password 'admin123'
    admin_hdrs = _login(seeded_client, "admin", "admin123")
    me_admin = seeded_client.get("/api/v1/auth/me", headers=admin_hdrs)
    assert me_admin.status_code == 200
    assert me_admin.json()["data"]["role"] == "ROLE_ADMIN"

    # 2. Doctor login
    doc_hdrs = _login(seeded_client, "dr.meera@medicare.ai", "Doctor@123")
    me_doc = seeded_client.get("/api/v1/auth/me", headers=doc_hdrs)
    assert me_doc.status_code == 200
    assert me_doc.json()["data"]["role"] == "ROLE_DOCTOR"

    # 3. Patient login
    pat_hdrs = _login(seeded_client, "ananya@medicare.ai", "Patient@123")
    me_pat = seeded_client.get("/api/v1/auth/me", headers=pat_hdrs)
    assert me_pat.status_code == 200
    assert me_pat.json()["data"]["role"] == "ROLE_USER"

    # 4. Invalid password must fail with 401
    bad_res = seeded_client.post("/api/v1/auth/login", json={"email": "admin", "password": "wrong"})
    assert bad_res.status_code == 401

    # 5. RBAC: Patient & Doctor must get 403 on Admin routes
    for hdrs in (doc_hdrs, pat_hdrs):
        assert seeded_client.get("/api/v1/admin/stats", headers=hdrs).status_code == 403
        assert seeded_client.get("/api/v1/admin/doctors", headers=hdrs).status_code == 403
        assert seeded_client.get("/api/v1/admin/patients", headers=hdrs).status_code == 403
        assert seeded_client.get("/api/v1/admin/appointments", headers=hdrs).status_code == 403

    # 6. Admin can see >= 10 doctors and >= 10 patients
    docs_res = seeded_client.get("/api/v1/admin/doctors", headers=admin_hdrs)
    assert docs_res.status_code == 200
    assert len(docs_res.json()["data"]) >= 10

    pats_res = seeded_client.get("/api/v1/admin/patients", headers=admin_hdrs)
    assert pats_res.status_code == 200
    assert len(pats_res.json()["data"]) >= 10


def test_eight_step_patient_health_report_persistence(seeded_client: TestClient):
    pat_hdrs = _login(seeded_client, "ananya@medicare.ai", "Patient@123")
    payload = {
        "report_title": "Annual Health Assessment 2026",
        "patient_name": "Ananya Sharma",
        "patient_email": "ananya@medicare.ai",
        "patient_phone": "9811122334",
        "step_1_basic": {"full_name": "Ananya Sharma", "blood_group": "B+", "height_cm": 165, "weight_kg": 58.5},
        "step_2_emergency": {"contact_name": "Rajesh Sharma", "relationship": "Parent", "phone": "9811122335"},
        "step_3_medical_history": {"has_conditions": "Yes", "conditions": ["Asthma"]},
        "step_4_allergies": {"has_allergies": "Yes", "allergen": "Penicillin"},
        "step_5_medications": {"taking_medications": "Yes", "medication_name": "Budesonide"},
        "step_6_lifestyle": {"sleep_hours": 7, "water_litres": 2.5},
        "step_7_vitals": {"bp": "118/76 mmHg", "bp_systolic": 118, "bp_diastolic": 76, "heart_rate_bpm": 72},
        "step_8_consent": {"privacy": True, "terms": True, "medical": True},
    }
    create_res = seeded_client.post("/api/v1/reports/health-profile", json=payload, headers=pat_hdrs)
    assert create_res.status_code == 201
    created = create_res.json()["data"]
    assert created["patient_name"] == "Ananya Sharma"
    assert created["step_7_vitals"]["bp"] == "118/76 mmHg"

    # Verify persistence via GET
    list_res = seeded_client.get("/api/v1/reports/health-profile", headers=pat_hdrs)
    assert list_res.status_code == 200
    items = list_res.json()["data"]
    assert any(r["id"] == created["id"] for r in items)


def test_independent_medication_buttons_and_isolation(seeded_client: TestClient):
    pat_hdrs = _login(seeded_client, "ananya@medicare.ai", "Patient@123")
    other_hdrs = _login(seeded_client, "rohan@medicare.ai", "Patient@123")

    meds_res = seeded_client.get("/api/v1/medications", headers=pat_hdrs)
    assert meds_res.status_code == 200
    meds = meds_res.json()["data"]
    assert len(meds) >= 3

    m1, m2, m3 = meds[0]["id"], meds[1]["id"], meds[2]["id"]

    # Set independent statuses: m1=Taken, m2=Skipped, m3=Upcoming
    assert seeded_client.put(f"/api/v1/medications/{m1}/toggle", json={"status": "Taken"}, headers=pat_hdrs).status_code == 200
    assert seeded_client.put(f"/api/v1/medications/{m2}/toggle", json={"status": "Skipped"}, headers=pat_hdrs).status_code == 200
    assert seeded_client.put(f"/api/v1/medications/{m3}/toggle", json={"status": "Upcoming"}, headers=pat_hdrs).status_code == 200

    # Verify each medication retained its independent status
    refreshed = {m["id"]: m["today_status"] for m in seeded_client.get("/api/v1/medications", headers=pat_hdrs).json()["data"]}
    assert refreshed[m1] == "Taken"
    assert refreshed[m2] == "Skipped"
    assert refreshed[m3] == "Upcoming"

    # Verify MedicationLog history recorded
    hist_res = seeded_client.get("/api/v1/medications/history", headers=pat_hdrs)
    assert hist_res.status_code == 200
    assert len(hist_res.json()["data"]) >= 3

    # Verify another patient cannot modify Ananya's medication
    unauth = seeded_client.put(f"/api/v1/medications/{m1}/toggle", json={"status": "Skipped"}, headers=other_hdrs)
    assert unauth.status_code == 404


def test_patient_doctor_appointments_and_visits_workflow(seeded_client: TestClient):
    pat_hdrs = _login(seeded_client, "rohan@medicare.ai", "Patient@123")
    doc_hdrs = _login(seeded_client, "dr.arjun@medicare.ai", "Doctor@123")

    # 1. Patient searches doctors
    docs_res = seeded_client.get("/api/v1/appointments/doctors?specialization=Cardiologist", headers=pat_hdrs)
    assert docs_res.status_code == 200
    cardiologists = docs_res.json()["data"]
    assert len(cardiologists) >= 1
    dr_arjun = cardiologists[0]

    # 2. Patient books appointment
    slot_dt = "2026-12-20T10:30:00Z"
    book_res = seeded_client.post(
        "/api/v1/appointments",
        json={
            "doctor_id": dr_arjun["user_id"],
            "doctor_name": dr_arjun["full_name"],
            "specialty": dr_arjun["specialization"],
            "clinic_name": dr_arjun["clinic_name"],
            "appointment_datetime": slot_dt,
            "notes": "Chest checkup & ECG",
        },
        headers=pat_hdrs,
    )
    assert book_res.status_code == 201
    appt_id = book_res.json()["data"]["id"]
    assert book_res.json()["data"]["status"] == "Pending"

    # 3. Duplicate booking on same doctor + slot must return 409 Conflict
    dup_res = seeded_client.post(
        "/api/v1/appointments",
        json={
            "doctor_id": dr_arjun["user_id"],
            "doctor_name": dr_arjun["full_name"],
            "appointment_datetime": slot_dt,
        },
        headers=pat_hdrs,
    )
    assert dup_res.status_code == 409

    # 4. Doctor confirms and completes appointment
    conf_res = seeded_client.put(f"/api/v1/appointments/{appt_id}", json={"status": "Confirmed"}, headers=doc_hdrs)
    assert conf_res.status_code == 200
    assert conf_res.json()["data"]["status"] == "Confirmed"

    comp_res = seeded_client.put(f"/api/v1/appointments/{appt_id}", json={"status": "Completed"}, headers=doc_hdrs)
    assert comp_res.status_code == 200
    assert comp_res.json()["data"]["status"] == "Completed"

    # 5. Verify linked Visit record exists and is Completed
    visits_res = seeded_client.get("/api/v1/appointments/visits", headers=pat_hdrs)
    assert visits_res.status_code == 200
    visits = visits_res.json()["data"]
    matching = [v for v in visits if v["appointment_id"] == appt_id]
    assert len(matching) == 1
    assert matching[0]["status"] == "Completed"
    assert matching[0]["doctor_name"] == dr_arjun["full_name"]


def test_pdf_corrupted_rejection_and_structured_ai_analysis(seeded_client: TestClient):
    pat_hdrs = _login(seeded_client, "ananya@medicare.ai", "Patient@123")

    # 1. Corrupted binary PDF must be rejected cleanly with 400
    corrupted_bytes = b"%PDF-1.4\xff\xfe\x00\x01\x99\x88corrupted"
    res_bad = seeded_client.post(
        "/api/v1/reports/upload",
        files={"file": ("corrupted.pdf", io.BytesIO(corrupted_bytes), "application/pdf")},
        headers=pat_hdrs,
    )
    assert res_bad.status_code == 400

    # 2. Valid diagnostic content returns structured AI analysis
    good_bytes = b"%PDF-1.4\nHaemoglobin: 13.8 g/dL\nLDL Cholesterol: 145 mg/dL\n"
    res_ok = seeded_client.post(
        "/api/v1/reports/upload",
        files={"file": ("lipid_panel.pdf", io.BytesIO(good_bytes), "application/pdf")},
        headers=pat_hdrs,
    )
    assert res_ok.status_code == 201
    data = res_ok.json()["data"]
    structured = data.get("ai_analysis_structured")
    assert structured is not None
    assert "report_summary" in structured
    assert len(structured["values_requiring_attention"]) == 1
    assert structured["values_requiring_attention"][0]["test_name"] == "LDL Cholesterol"
    assert len(structured["normal_findings"]) == 1
    assert "disclaimer" in structured
