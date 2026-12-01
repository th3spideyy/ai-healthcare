import sys
import asyncio
from datetime import date, datetime, timedelta, timezone
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from backend.core.config import settings
from backend.core.security import hash_password
from backend.db.base import Base
from backend.db.session import async_engine, AsyncSessionLocal
from backend.db.models.user import User, UserProfile, DoctorProfile
from backend.db.models.medication import Medication, MedicationLog
from backend.db.models.appointment import Appointment, Visit
from backend.db.models.knowledge import KnowledgeDocument


DEMO_DOCTORS = [
    {
        "doctor_code": "DOC-1001",
        "username": "dr.meera",
        "email": "dr.meera@medicare.ai",
        "full_name": "Dr. Meera Shah",
        "specialization": "General Physician",
        "qualification": "MBBS, MD (Internal Medicine)",
        "experience_years": 12,
        "consultation_fee": 500,
        "clinic_name": "Apex Healthcare Clinic",
        "city": "Bhopal",
        "phone": "9826011001",
        "bio": "Senior General Physician specializing in preventive medicine, diabetes management, and chronic care.",
    },
    {
        "doctor_code": "DOC-1002",
        "username": "dr.arjun",
        "email": "dr.arjun@medicare.ai",
        "full_name": "Dr. Arjun Rao",
        "specialization": "Cardiologist",
        "qualification": "MBBS, MD, DM (Cardiology)",
        "experience_years": 15,
        "consultation_fee": 900,
        "clinic_name": "HeartCare Specialty Center",
        "city": "Mumbai",
        "phone": "9826011002",
        "bio": "Interventional cardiologist focused on hypertension, lipid disorders, and preventive cardiac health.",
    },
    {
        "doctor_code": "DOC-1003",
        "username": "dr.neha",
        "email": "dr.neha@medicare.ai",
        "full_name": "Dr. Neha Kapoor",
        "specialization": "Dermatologist",
        "qualification": "MBBS, MD (Dermatology, Venereology & Leprology)",
        "experience_years": 9,
        "consultation_fee": 700,
        "clinic_name": "Skin & Wellness Studio",
        "city": "Delhi",
        "phone": "9826011003",
        "bio": "Clinical dermatologist treating eczema, allergic skin conditions, and hair/scalp disorders.",
    },
    {
        "doctor_code": "DOC-1004",
        "username": "dr.vikram",
        "email": "dr.vikram@medicare.ai",
        "full_name": "Dr. Vikram Joshi",
        "specialization": "Neurologist",
        "qualification": "MBBS, MD, DM (Neurology)",
        "experience_years": 14,
        "consultation_fee": 1000,
        "clinic_name": "NeuroLife Institute",
        "city": "Pune",
        "phone": "9826011004",
        "bio": "Specialist in migraine, epilepsy, peripheral neuropathy, and stroke rehabilitation.",
    },
    {
        "doctor_code": "DOC-1005",
        "username": "dr.siddharth",
        "email": "dr.siddharth@medicare.ai",
        "full_name": "Dr. Siddharth Verma",
        "specialization": "Orthopedic Specialist",
        "qualification": "MBBS, MS (Orthopedics)",
        "experience_years": 11,
        "consultation_fee": 800,
        "clinic_name": "OrthoPlus Bone & Joint Clinic",
        "city": "Indore",
        "phone": "9826011005",
        "bio": "Orthopedic surgeon focusing on joint pain, sports injuries, arthritis, and spine care.",
    },
    {
        "doctor_code": "DOC-1006",
        "username": "dr.kavita",
        "email": "dr.kavita@medicare.ai",
        "full_name": "Dr. Kavita Nair",
        "specialization": "Pediatrician",
        "qualification": "MBBS, MD (Pediatrics)",
        "experience_years": 10,
        "consultation_fee": 600,
        "clinic_name": "Rainbow Child Care",
        "city": "Bengaluru",
        "phone": "9826011006",
        "bio": "Pediatrician dedicated to child growth, immunization schedules, and adolescent wellness.",
    },
    {
        "doctor_code": "DOC-1007",
        "username": "dr.priya",
        "email": "dr.priya@medicare.ai",
        "full_name": "Dr. Priya Deshmukh",
        "specialization": "Gynecologist",
        "qualification": "MBBS, MS (Obstetrics & Gynecology)",
        "experience_years": 13,
        "consultation_fee": 750,
        "clinic_name": "Matrika Women's Health",
        "city": "Hyderabad",
        "phone": "9826011007",
        "bio": "Women's health specialist experienced in PCOS, prenatal care, and hormonal health.",
    },
    {
        "doctor_code": "DOC-1008",
        "username": "dr.rohit",
        "email": "dr.rohit@medicare.ai",
        "full_name": "Dr. Rohit Malhotra",
        "specialization": "ENT Specialist",
        "qualification": "MBBS, MS (ENT)",
        "experience_years": 8,
        "consultation_fee": 650,
        "clinic_name": "ClearVoice ENT Care",
        "city": "Jaipur",
        "phone": "9826011008",
        "bio": "Ear, nose, and throat specialist treating sinusitis, hearing loss, and allergic rhinitis.",
    },
    {
        "doctor_code": "DOC-1009",
        "username": "dr.sneha",
        "email": "dr.sneha@medicare.ai",
        "full_name": "Dr. Sneha Kulkarni",
        "specialization": "Ophthalmologist",
        "qualification": "MBBS, MS (Ophthalmology)",
        "experience_years": 11,
        "consultation_fee": 700,
        "clinic_name": "VisionPlus Eye Center",
        "city": "Nagpur",
        "phone": "9826011009",
        "bio": "Comprehensive eye specialist managing refractive errors, diabetic retinopathy, and dry eye.",
    },
    {
        "doctor_code": "DOC-1010",
        "username": "dr.aditya",
        "email": "dr.aditya@medicare.ai",
        "full_name": "Dr. Aditya Sen",
        "specialization": "Psychiatrist",
        "qualification": "MBBS, MD (Psychiatry)",
        "experience_years": 9,
        "consultation_fee": 850,
        "clinic_name": "MindCare Wellness Clinic",
        "city": "Kolkata",
        "phone": "9826011010",
        "bio": "Psychiatrist offering evidence-based support for anxiety, sleep disorders, and stress management.",
    },
]

DEMO_PATIENTS = [
    {"patient_code": "PAT-1001", "username": "ananya", "email": "ananya@medicare.ai", "full_name": "Ananya Sharma", "dob": date(1996, 5, 14), "gender": "Female", "blood_group": "B+", "phone": "9811122334", "height_cm": 165.0, "weight_kg": 58.5, "city": "Bhopal", "allergies": "Penicillin", "chronic_conditions": "Mild intermittent asthma"},
    {"patient_code": "PAT-1002", "username": "rohan", "email": "rohan@medicare.ai", "full_name": "Rohan Desai", "dob": date(1989, 8, 22), "gender": "Male", "blood_group": "O+", "phone": "9822233445", "height_cm": 176.0, "weight_kg": 74.0, "city": "Mumbai", "allergies": "None", "chronic_conditions": "Borderline hypertension"},
    {"patient_code": "PAT-1003", "username": "aisha", "email": "aisha@medicare.ai", "full_name": "Aisha Khan", "dob": date(1993, 2, 11), "gender": "Female", "blood_group": "A+", "phone": "9833344556", "height_cm": 160.0, "weight_kg": 54.0, "city": "Delhi", "allergies": "Dust mites", "chronic_conditions": "Allergic rhinitis"},
    {"patient_code": "PAT-1004", "username": "karthik", "email": "karthik@medicare.ai", "full_name": "Karthik Iyer", "dob": date(1984, 11, 3), "gender": "Male", "blood_group": "AB+", "phone": "9844455667", "height_cm": 172.0, "weight_kg": 78.0, "city": "Bengaluru", "allergies": "Sulfa drugs", "chronic_conditions": "Type 2 Diabetes"},
    {"patient_code": "PAT-1005", "username": "pooja", "email": "pooja@medicare.ai", "full_name": "Pooja Patel", "dob": date(1998, 7, 19), "gender": "Female", "blood_group": "O-", "phone": "9855566778", "height_cm": 162.0, "weight_kg": 56.0, "city": "Ahmedabad", "allergies": "Peanuts", "chronic_conditions": "None"},
    {"patient_code": "PAT-1006", "username": "rahul", "email": "rahul@medicare.ai", "full_name": "Rahul Verma", "dob": date(1991, 4, 27), "gender": "Male", "blood_group": "B-", "phone": "9866677889", "height_cm": 179.0, "weight_kg": 80.5, "city": "Indore", "allergies": "None", "chronic_conditions": "Migraine"},
    {"patient_code": "PAT-1007", "username": "divya", "email": "divya@medicare.ai", "full_name": "Divya Menon", "dob": date(1995, 9, 8), "gender": "Female", "blood_group": "A-", "phone": "9877788990", "height_cm": 158.0, "weight_kg": 52.0, "city": "Kochi", "allergies": "Shellfish", "chronic_conditions": "Hypothyroidism"},
    {"patient_code": "PAT-1008", "username": "aravind", "email": "aravind@medicare.ai", "full_name": "Aravind Reddy", "dob": date(1979, 12, 15), "gender": "Male", "blood_group": "O+", "phone": "9888899001", "height_cm": 174.0, "weight_kg": 82.0, "city": "Hyderabad", "allergies": "Aspirin", "chronic_conditions": "Osteoarthritis"},
    {"patient_code": "PAT-1009", "username": "simran", "email": "simran@medicare.ai", "full_name": "Simran Kaur", "dob": date(2000, 1, 25), "gender": "Female", "blood_group": "B+", "phone": "9899900112", "height_cm": 167.0, "weight_kg": 60.0, "city": "Chandigarh", "allergies": "None", "chronic_conditions": "Iron deficiency anemia"},
    {"patient_code": "PAT-1010", "username": "nikhil", "email": "nikhil@medicare.ai", "full_name": "Nikhil Gupta", "dob": date(1987, 6, 30), "gender": "Male", "blood_group": "AB-", "phone": "9810011223", "height_cm": 175.0, "weight_kg": 76.0, "city": "Jaipur", "allergies": "Latex", "chronic_conditions": "Mild dyslipidemia"},
]


async def seed_data(session: AsyncSession) -> None:
    """Seeds admin (admin/admin123), 10 doctors, 10 patients, medications, appointments, and visits."""
    # 1. Seed Admin Account (username: admin, password: admin123)
    res_admin = await session.execute(select(User).where(User.username == "admin"))
    admin_user = res_admin.scalars().first()
    if not admin_user:
        admin_user = User(
            username="admin",
            email="admin@medicare.ai",
            password_hash=hash_password("admin123"),
            role="ROLE_ADMIN",
            is_active=True,
        )
        session.add(admin_user)
        await session.flush()

        session.add(UserProfile(
            user_id=admin_user.id,
            patient_code="ADM-0001",
            full_name="System Administrator",
            phone="9800000001",
            preferred_language="English",
            country="India",
            city="Bhopal",
        ))
        session.add(KnowledgeDocument(
            title="Consensus Guidelines on Preventive Cardiovascular Health 2026",
            category="Cardiology",
            source_url="https://clinical.health.gov.in/guidelines/cvd-2026",
            uploaded_by=admin_user.id,
            status="Reviewed"
        ))

    # 2. Seed 10 Doctors
    doctor_users = []
    default_availability = {
        "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
        "slots": ["09:30", "10:30", "11:30", "14:00", "15:30", "17:00"],
    }
    doctor_pwd_hash = hash_password("Doctor@123")
    for d in DEMO_DOCTORS:
        existing = (await session.execute(select(User).where(User.email == d["email"]))).scalars().first()
        if existing:
            doctor_users.append(existing)
            continue
        u = User(
            username=d["username"],
            email=d["email"],
            password_hash=doctor_pwd_hash,
            role="ROLE_DOCTOR",
            is_active=True,
        )
        session.add(u)
        await session.flush()
        dp = DoctorProfile(
            user_id=u.id,
            doctor_code=d["doctor_code"],
            full_name=d["full_name"],
            specialization=d["specialization"],
            qualification=d["qualification"],
            experience_years=d["experience_years"],
            consultation_fee=d["consultation_fee"],
            clinic_name=d["clinic_name"],
            city=d["city"],
            phone=d["phone"],
            availability=default_availability,
            bio=d["bio"],
            is_available=True,
        )
        session.add(dp)
        doctor_users.append(u)

    # 3. Seed 10 Patients
    patient_users = []
    patient_pwd_hash = hash_password("Patient@123")
    for p in DEMO_PATIENTS:
        existing = (await session.execute(select(User).where(User.email == p["email"]))).scalars().first()
        if existing:
            patient_users.append(existing)
            continue
        u = User(
            username=p["username"],
            email=p["email"],
            password_hash=patient_pwd_hash,
            role="ROLE_USER",
            is_active=True,
        )
        session.add(u)
        await session.flush()
        up = UserProfile(
            user_id=u.id,
            patient_code=p["patient_code"],
            full_name=p["full_name"],
            date_of_birth=p["dob"],
            gender=p["gender"],
            blood_group=p["blood_group"],
            phone=p["phone"],
            emergency_contact=p["phone"],
            height_cm=p["height_cm"],
            weight_kg=p["weight_kg"],
            city=p["city"],
            country="India",
            allergies=p["allergies"],
            chronic_conditions=p["chronic_conditions"],
        )
        session.add(up)
        patient_users.append(u)

    await session.flush()

    # 4. Seed 3+ independent Medications for the primary demo patient (Ananya) if none exist
    if patient_users:
        primary_patient = patient_users[0]
        existing_meds = (await session.execute(select(Medication).where(Medication.user_id == primary_patient.id))).scalars().all()
        if not existing_meds:
            meds_seed = [
                Medication(
                    user_id=primary_patient.id,
                    medication_name="Budesonide Inhaler",
                    dosage="200 mcg · 1 puff",
                    frequency="Twice daily",
                    scheduled_time="09:00 AM",
                    duration="Ongoing (90 days)",
                    prescribing_doctor="Dr. Meera Shah",
                    start_date=date.today() - timedelta(days=30),
                    instructions="Rinse mouth with water after inhalation.",
                    category="Inhaler / Respiratory",
                    is_active=True,
                    today_status="Taken",
                    last_action_at=datetime.now(timezone.utc),
                ),
                Medication(
                    user_id=primary_patient.id,
                    medication_name="Vitamin D3 Supplement",
                    dosage="1000 IU · 1 tablet",
                    frequency="Once daily",
                    scheduled_time="01:00 PM",
                    duration="60 days",
                    prescribing_doctor="Dr. Meera Shah",
                    start_date=date.today() - timedelta(days=15),
                    instructions="Take after lunch with a full glass of water.",
                    category="Vitamin / Supplement",
                    is_active=True,
                    today_status="Upcoming",
                ),
                Medication(
                    user_id=primary_patient.id,
                    medication_name="Montelukast Sodium",
                    dosage="10 mg · 1 tablet",
                    frequency="Once daily",
                    scheduled_time="08:00 PM",
                    duration="30 days",
                    prescribing_doctor="Dr. Arjun Rao",
                    start_date=date.today() - timedelta(days=10),
                    instructions="Take in the evening before bedtime.",
                    category="Respiratory",
                    is_active=True,
                    today_status="Upcoming",
                ),
            ]
            for m in meds_seed:
                session.add(m)
            await session.flush()
            session.add(MedicationLog(
                medication_id=meds_seed[0].id,
                user_id=primary_patient.id,
                log_date=date.today(),
                scheduled_time=meds_seed[0].scheduled_time,
                status="Taken",
                action_timestamp=datetime.now(timezone.utc),
            ))

        # 5. Seed sample Appointments & Visits linking patients and doctors
        existing_appts = (await session.execute(select(Appointment).where(Appointment.user_id == primary_patient.id))).scalars().all()
        if not existing_appts and len(doctor_users) >= 3:
            now = datetime.now(timezone.utc)
            appts_seed = [
                Appointment(
                    user_id=primary_patient.id,
                    doctor_id=doctor_users[0].id,
                    patient_name="Ananya Sharma",
                    doctor_name="Dr. Meera Shah",
                    specialty="General Physician",
                    clinic_name="Apex Healthcare Clinic",
                    appointment_datetime=(now + timedelta(days=2)).replace(hour=10, minute=30, second=0, microsecond=0),
                    status="Confirmed",
                    notes="Annual preventive wellness review & lab panel discussion.",
                ),
                Appointment(
                    user_id=primary_patient.id,
                    doctor_id=doctor_users[1].id,
                    patient_name="Ananya Sharma",
                    doctor_name="Dr. Arjun Rao",
                    specialty="Cardiologist",
                    clinic_name="HeartCare Specialty Center",
                    appointment_datetime=(now + timedelta(days=5)).replace(hour=14, minute=0, second=0, microsecond=0),
                    status="Pending",
                    notes="Lipid profile follow-up consultation.",
                ),
                Appointment(
                    user_id=primary_patient.id,
                    doctor_id=doctor_users[2].id,
                    patient_name="Ananya Sharma",
                    doctor_name="Dr. Neha Kapoor",
                    specialty="Dermatologist",
                    clinic_name="Skin & Wellness Studio",
                    appointment_datetime=(now - timedelta(days=7)).replace(hour=11, minute=30, second=0, microsecond=0),
                    status="Completed",
                    notes="Seasonal skin allergy consultation.",
                ),
            ]
            for a in appts_seed:
                session.add(a)
            await session.flush()
            for a in appts_seed:
                session.add(Visit(
                    appointment_id=a.id,
                    patient_id=a.user_id,
                    doctor_id=a.doctor_id,
                    patient_name=a.patient_name or "Ananya Sharma",
                    doctor_name=a.doctor_name,
                    visit_date=a.appointment_datetime.date(),
                    visit_time=a.appointment_datetime.strftime("%I:%M %p"),
                    chief_complaint=a.notes,
                    diagnosis_notes="Routine preventive assessment completed." if a.status == "Completed" else None,
                    status="Completed" if a.status == "Completed" else "Scheduled",
                ))

    await session.commit()
    print("Seeded admin (admin/admin123), 10 doctors, 10 patients, medications, appointments, and visits.")


async def init_db(use_sqlite_fallback: bool = False) -> None:
    """Initializes database schema and seeds demo data."""
    if use_sqlite_fallback or settings.DATABASE_URL.startswith("sqlite"):
        db_url = settings.DATABASE_URL if settings.DATABASE_URL.startswith("sqlite") else "sqlite+aiosqlite:///./healthcare_dev.db"
        target_engine = create_async_engine(db_url, echo=False)
        target_session_factory = async_sessionmaker(bind=target_engine, class_=AsyncSession, expire_on_commit=False)
        async with target_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with target_session_factory() as session:
            await seed_data(session)
        await target_engine.dispose()
        return

    try:
        async with asyncio.timeout(5.0):
            async with async_engine.begin() as conn:
                if conn.dialect.name == "postgresql":
                    try:
                        async with conn.begin_nested():
                            await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
                    except Exception:
                        pass
                await conn.run_sync(Base.metadata.create_all)

        async with AsyncSessionLocal() as session:
            await seed_data(session)
    except Exception as err:
        print(f"PostgreSQL unreachable ({err}), falling back to SQLite...")
        await init_db(use_sqlite_fallback=True)


if __name__ == "__main__":
    force_sqlite = "--sqlite" in sys.argv
    asyncio.run(init_db(use_sqlite_fallback=force_sqlite))
