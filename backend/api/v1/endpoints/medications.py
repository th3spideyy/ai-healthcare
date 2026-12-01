"""
MediCare AI — Medication & Daily Schedule API Controller
Conforms to FR-06.1 (Medication Registration), FR-06.2 (Daily Dose Adherence Checklist),
FR-06.3 (Physician Guidance Warning), and US-05 (Medication Schedule Tracking).
"""

from datetime import date
from typing import List, Optional
import logging
from fastapi import APIRouter, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.schemas.common import APIResponse
from backend.schemas.medications import (
    MedicationCreate,
    MedicationUpdate,
    MedicationResponse,
    DoseToggleRequest,
    MedicationLogResponse,
)
from backend.core.errors import ResourceNotFoundException
from backend.api.deps import get_current_active_user
from backend.db.session import get_db
from backend.db.models.medication import Medication
from backend.repositories.medication_repo import medication_repo

logger = logging.getLogger(__name__)
router = APIRouter()

# Fallback in-memory medications store
mock_medications_db = [
    {
        "id": 1,
        "user_id": 1,
        "medication_name": "Sample medication A",
        "dosage": "100 mcg · 1 puff",
        "frequency": "Twice daily",
        "start_date": date(2026, 10, 1),
        "end_date": None,
        "instructions": "Inhale morning and evening with water rinse.",
        "category": "Inhaler / Respiratory",
        "is_active": True,
        "today_status": "Taken"
    },
    {
        "id": 2,
        "user_id": 1,
        "medication_name": "Sample medication B",
        "dosage": "1 tablet (500 mg)",
        "frequency": "Once daily with food",
        "start_date": date(2026, 9, 15),
        "end_date": None,
        "instructions": "Take after breakfast with a full glass of water.",
        "category": "Maintenance",
        "is_active": True,
        "today_status": "Upcoming"
    }
]


def _med_to_response(m: Medication) -> MedicationResponse:
    return MedicationResponse(
        id=m.id,
        user_id=m.user_id,
        medication_name=m.medication_name,
        dosage=m.dosage,
        frequency=m.frequency,
        scheduled_time=m.scheduled_time or "09:00 AM",
        duration=m.duration,
        prescribing_doctor=m.prescribing_doctor,
        start_date=m.start_date,
        end_date=m.end_date,
        instructions=m.instructions,
        category=m.category,
        is_active=m.is_active,
        today_status=m.today_status,
        last_action_at=m.last_action_at,
    )


@router.get("", response_model=APIResponse[List[MedicationResponse]], status_code=status.HTTP_200_OK)
async def list_medications(
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[List[MedicationResponse]]:
    """Lists registered prescriptions for the current patient (FR-06.1)."""
    db_meds = await medication_repo.get_by_user(session, user_id=current_user["id"], active_only=False)
    items = [_med_to_response(m) for m in db_meds]
    return APIResponse(
        status="success",
        message="Medications schedule retrieved.",
        data=items
    )


@router.get("/history", response_model=APIResponse[List[MedicationLogResponse]], status_code=status.HTTP_200_OK)
async def list_medication_history(
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[List[MedicationLogResponse]]:
    """Lists medication adherence history logs for the current patient."""
    meds = await medication_repo.get_by_user(session, user_id=current_user["id"], active_only=False)
    med_names = {m.id: m.medication_name for m in meds}
    logs = await medication_repo.get_logs_by_user(session, user_id=current_user["id"], limit=50)
    items = [
        MedicationLogResponse(
            id=l.id,
            medication_id=l.medication_id,
            medication_name=med_names.get(l.medication_id, f"Medication #{l.medication_id}"),
            user_id=l.user_id,
            log_date=l.log_date,
            scheduled_time=l.scheduled_time,
            status=l.status,
            action_timestamp=l.action_timestamp,
        )
        for l in logs
    ]
    return APIResponse(
        status="success",
        message="Medication adherence history retrieved.",
        data=items,
    )


@router.post("", response_model=APIResponse[MedicationResponse], status_code=status.HTTP_201_CREATED)
async def create_medication(
    payload: MedicationCreate,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[MedicationResponse]:
    """Adds a new medication to the patient's schedule (FR-06.1)."""
    user_id = current_user["id"]
    med = Medication(
        user_id=user_id,
        medication_name=payload.medication_name,
        dosage=payload.dosage,
        frequency=payload.frequency,
        scheduled_time=payload.scheduled_time or "09:00 AM",
        duration=payload.duration,
        prescribing_doctor=payload.prescribing_doctor,
        start_date=payload.start_date,
        end_date=payload.end_date,
        instructions=payload.instructions,
        category=payload.category,
        is_active=True,
        today_status="Upcoming"
    )
    session.add(med)
    await session.commit()
    await session.refresh(med)
    return APIResponse(
        status="success",
        message=f"Medication '{payload.medication_name}' added to schedule.",
        data=_med_to_response(med)
    )


@router.put("/{medication_id}/toggle", response_model=APIResponse[MedicationResponse], status_code=status.HTTP_200_OK)
async def toggle_dose_status(
    medication_id: int,
    payload: DoseToggleRequest,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[MedicationResponse]:
    """Updates dose adherence status for a single medication: Taken, Skipped, or Upcoming."""
    user_id = current_user["id"]
    updated = await medication_repo.toggle_status(
        session,
        user_id=user_id,
        medication_id=medication_id,
        new_status=payload.status,
        log_date=payload.log_date,
    )
    if not updated:
        raise ResourceNotFoundException("Medication", medication_id)

    await session.commit()
    return APIResponse(
        status="success",
        message=f"'{updated.medication_name}' marked as {payload.status}.",
        data=_med_to_response(updated)
    )


@router.delete("/{medication_id}", response_model=APIResponse[None], status_code=status.HTTP_200_OK)
async def delete_medication(
    medication_id: int,
    current_user: dict = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_db)
) -> APIResponse[None]:
    """Deletes a medication entry from patient tracking."""
    user_id = current_user["id"]
    deleted = await medication_repo.delete_medication(session, user_id=user_id, medication_id=medication_id)
    if not deleted:
        raise ResourceNotFoundException("Medication", medication_id)
    await session.commit()
    return APIResponse(
        status="success",
        message=f"Medication {medication_id} removed from records."
    )
