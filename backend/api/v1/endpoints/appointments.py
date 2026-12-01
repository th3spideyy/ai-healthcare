"""
MediCare AI — Clinical Appointment & Visit API Controller
Supports Patient booking, Doctor appointment management, Slot conflict prevention,
and linked Visit Appointment records.
"""

from datetime import datetime, timezone, timedelta
from typing import List, Optional
import logging
from fastapi import APIRouter, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.schemas.common import APIResponse
from backend.schemas.appointments import (
    DoctorPublicProfile,
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
    VisitCreateOrUpdate,
    VisitResponse,
)
from backend.core.errors import (
    HealthcareAPIException,
    ResourceNotFoundException,
    ForbiddenException,
)
from backend.api.deps import get_current_active_user
from backend.db.session import get_db
from backend.db.models.appointment import Appointment
from backend.repositories.appointment_repo import appointment_repo
from backend.repositories.user_repo import user_repo

logger = logging.getLogger(__name__)
router = APIRouter()

VALID_STATUSES = {
    "pending": "Pending",
    "confirmed": "Confirmed",
    "completed": "Completed",
    "cancelled": "Cancelled",
    "rejected": "Rejected",
    "upcoming": "Pending",
    "scheduled": "Confirmed",
}


def _appt_to_response(a: Appointment) -> AppointmentResponse:
    return AppointmentResponse(
        id=a.id,
        user_id=a.user_id,
        doctor_id=a.doctor_id,
        patient_name=a.patient_name,
        doctor_name=a.doctor_name,
        specialty=a.specialty,
        clinic_name=a.clinic_name,
        appointment_datetime=a.appointment_datetime,
        status=a.status,
        notes=a.notes,
        cancellation_reason=a.cancellation_reason,
    )


@router.get("/doctors", response_model=APIResponse[List[DoctorPublicProfile]], status_code=status.HTTP_200_OK)
async def list_doctors(
    specialization: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[List[DoctorPublicProfile]]:
    """Lists available doctors with optional specialization and search filters."""
    doctors = await user_repo.list_doctors(session, specialization=specialization, search=search)
    items = [
        DoctorPublicProfile(
            user_id=d.user_id,
            doctor_code=d.doctor_code,
            full_name=d.full_name,
            email=d.user.email if d.user else None,
            specialization=d.specialization,
            qualification=d.qualification,
            experience_years=d.experience_years,
            consultation_fee=d.consultation_fee,
            clinic_name=d.clinic_name,
            city=d.city,
            phone=d.phone,
            availability=d.availability,
            bio=d.bio,
            is_available=d.is_available,
        )
        for d in doctors
    ]
    return APIResponse(
        status="success",
        message="Doctors directory retrieved.",
        data=items,
    )


@router.get("/visits", response_model=APIResponse[List[VisitResponse]], status_code=status.HTTP_200_OK)
async def list_visits(
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[List[VisitResponse]]:
    """Lists Visit Appointment records for the current patient, doctor, or admin."""
    visits = await appointment_repo.get_visits_for_actor(
        session, user_id=current_user["id"], role=current_user.get("role", "ROLE_USER")
    )
    items = [
        VisitResponse(
            id=v.id,
            appointment_id=v.appointment_id,
            patient_id=v.patient_id,
            doctor_id=v.doctor_id,
            patient_name=v.patient_name,
            doctor_name=v.doctor_name,
            visit_date=v.visit_date,
            visit_time=v.visit_time,
            chief_complaint=v.chief_complaint,
            diagnosis_notes=v.diagnosis_notes,
            vital_signs=v.vital_signs,
            status=v.status,
            created_at=v.created_at,
        )
        for v in visits
    ]
    return APIResponse(
        status="success",
        message="Visit appointments retrieved.",
        data=items,
    )


@router.put("/{appointment_id}/visit", response_model=APIResponse[VisitResponse], status_code=status.HTTP_200_OK)
async def update_visit_for_appointment(
    appointment_id: int,
    payload: VisitCreateOrUpdate,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[VisitResponse]:
    """Creates or updates the clinical Visit record linked to an appointment."""
    role = current_user.get("role", "ROLE_USER")
    appt = await appointment_repo.get_by_id_for_actor(
        session, appointment_id=appointment_id, user_id=current_user["id"], role=role
    )
    if not appt:
        raise ResourceNotFoundException("Appointment", appointment_id)

    visit = await appointment_repo.upsert_visit_for_appointment(
        session=session,
        appointment=appt,
        chief_complaint=payload.chief_complaint,
        diagnosis_notes=payload.diagnosis_notes,
        vital_signs=payload.vital_signs,
        status=payload.status,
    )
    await session.commit()
    return APIResponse(
        status="success",
        message="Visit record updated.",
        data=VisitResponse(
            id=visit.id,
            appointment_id=visit.appointment_id,
            patient_id=visit.patient_id,
            doctor_id=visit.doctor_id,
            patient_name=visit.patient_name,
            doctor_name=visit.doctor_name,
            visit_date=visit.visit_date,
            visit_time=visit.visit_time,
            chief_complaint=visit.chief_complaint,
            diagnosis_notes=visit.diagnosis_notes,
            vital_signs=visit.vital_signs,
            status=visit.status,
            created_at=visit.created_at,
        ),
    )


@router.get("", response_model=APIResponse[List[AppointmentResponse]], status_code=status.HTTP_200_OK)
async def list_appointments(
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[List[AppointmentResponse]]:
    """Lists appointments based on user role (Patient, Doctor, or Admin)."""
    role = current_user.get("role", "ROLE_USER")
    if role == "ROLE_ADMIN":
        db_appts = await appointment_repo.get_all_appointments(session)
    elif role == "ROLE_DOCTOR":
        db_appts = await appointment_repo.get_by_doctor(session, doctor_id=current_user["id"])
    else:
        db_appts = await appointment_repo.get_by_user(session, user_id=current_user["id"])

    items = [_appt_to_response(a) for a in db_appts]
    return APIResponse(
        status="success",
        message="Appointments schedule retrieved.",
        data=items
    )


@router.post("", response_model=APIResponse[AppointmentResponse], status_code=status.HTTP_201_CREATED)
async def create_appointment(
    payload: AppointmentCreate,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[AppointmentResponse]:
    """Books a new appointment with slot conflict & date validation and creates a linked Visit."""
    user_id = current_user["id"]
    appt_dt = payload.appointment_datetime
    if appt_dt.tzinfo is None:
        appt_dt = appt_dt.replace(tzinfo=timezone.utc)

    # Validate appointment is not in the past (allow 24h buffer for timezone / test payloads)
    if appt_dt < datetime.now(timezone.utc) - timedelta(hours=24):
        raise HealthcareAPIException(
            message="Appointment date and time cannot be in the past.",
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please select a valid upcoming date and time."
        )

    doctor_name = payload.doctor_name
    specialty = payload.specialty
    clinic_name = payload.clinic_name
    doctor_id = payload.doctor_id

    if doctor_id is not None:
        doc_prof = await user_repo.get_doctor_by_user_id(session, doctor_id)
        if doc_prof:
            if not doc_prof.is_available:
                raise HealthcareAPIException(
                    message=f"{doc_prof.full_name} is currently not accepting appointments.",
                    status_code=status.HTTP_400_BAD_REQUEST,
                )
            doctor_name = doc_prof.full_name
            specialty = specialty or doc_prof.specialization
            clinic_name = clinic_name or doc_prof.clinic_name

    # Prevent duplicate booking at the exact same slot
    conflict = await appointment_repo.check_slot_conflict(
        session,
        doctor_id=doctor_id,
        doctor_name=doctor_name,
        appointment_datetime=appt_dt,
    )
    if conflict:
        raise HealthcareAPIException(
            message=f"This time slot with {doctor_name} is already booked. Please choose another time.",
            status_code=status.HTTP_409_CONFLICT,
        )

    appt = Appointment(
        user_id=user_id,
        doctor_id=doctor_id,
        patient_name=current_user.get("full_name", "Patient"),
        doctor_name=doctor_name,
        specialty=specialty or "General Consultation",
        clinic_name=clinic_name or "MediCare Clinic",
        appointment_datetime=appt_dt,
        status="Pending",
        notes=payload.notes
    )
    session.add(appt)
    await session.flush()
    await session.refresh(appt)

    # Create linked Visit record
    await appointment_repo.upsert_visit_for_appointment(session, appt, status="Scheduled")
    await session.commit()

    return APIResponse(
        status="success",
        message=f"Appointment with {doctor_name} booked (Pending confirmation).",
        data=_appt_to_response(appt)
    )


@router.put("/{appointment_id}", response_model=APIResponse[AppointmentResponse], status_code=status.HTTP_200_OK)
async def update_appointment(
    appointment_id: int,
    payload: AppointmentUpdate,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[AppointmentResponse]:
    """Updates appointment status, datetime, or notes with role-based authorization."""
    role = current_user.get("role", "ROLE_USER")
    db_appt = await appointment_repo.get_by_id_for_actor(
        session, appointment_id=appointment_id, user_id=current_user["id"], role=role
    )
    if not db_appt:
        raise ResourceNotFoundException("Appointment", appointment_id)

    update_data = payload.model_dump(exclude_unset=True)

    # Normalize & authorize status changes
    if "status" in update_data and update_data["status"]:
        raw_s = update_data["status"].strip().lower()
        if raw_s not in VALID_STATUSES:
            raise HealthcareAPIException(
                message=f"Invalid appointment status '{update_data['status']}'.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        normalized_status = VALID_STATUSES[raw_s]
        if role == "ROLE_USER" and normalized_status in ("Confirmed", "Rejected", "Completed"):
            raise ForbiddenException("Only the assigned doctor or administrator can confirm, reject, or complete an appointment.")
        update_data["status"] = normalized_status

    # Check slot conflict on reschedule
    if "appointment_datetime" in update_data and update_data["appointment_datetime"]:
        new_dt = update_data["appointment_datetime"]
        if new_dt.tzinfo is None:
            new_dt = new_dt.replace(tzinfo=timezone.utc)
        conflict = await appointment_repo.check_slot_conflict(
            session,
            doctor_id=db_appt.doctor_id,
            doctor_name=db_appt.doctor_name,
            appointment_datetime=new_dt,
            exclude_appointment_id=db_appt.id,
        )
        if conflict:
            raise HealthcareAPIException(
                message="The requested reschedule slot is already booked.",
                status_code=status.HTTP_409_CONFLICT,
            )
        update_data["appointment_datetime"] = new_dt

    for k, v in update_data.items():
        if v is not None:
            setattr(db_appt, k, v)

    session.add(db_appt)
    await session.flush()

    # Sync linked Visit record
    visit_status = "Scheduled"
    if db_appt.status == "Completed":
        visit_status = "Completed"
    elif db_appt.status in ("Cancelled", "Rejected"):
        visit_status = "Cancelled"
    await appointment_repo.upsert_visit_for_appointment(session, db_appt, status=visit_status)

    await session.commit()
    await session.refresh(db_appt)
    return APIResponse(
        status="success",
        message=f"Appointment #{appointment_id} updated to {db_appt.status}.",
        data=_appt_to_response(db_appt)
    )


@router.delete("/{appointment_id}", response_model=APIResponse[None], status_code=status.HTTP_200_OK)
async def delete_appointment(
    appointment_id: int,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[None]:
    """Deletes an appointment consultation entry."""
    user_id = current_user["id"]
    deleted = await appointment_repo.delete_appointment(session, user_id=user_id, appointment_id=appointment_id)
    if not deleted:
        raise ResourceNotFoundException("Appointment", appointment_id)
    await session.commit()
    return APIResponse(
        status="success",
        message=f"Appointment {appointment_id} deleted successfully."
    )
