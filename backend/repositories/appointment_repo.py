from datetime import datetime
from typing import Optional, List, Any, Dict
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.models.appointment import Appointment, Visit
from backend.repositories.base import BaseRepository


class AppointmentRepository(BaseRepository[Appointment]):
    """Repository managing clinical appointments and visit records."""

    def __init__(self):
        super().__init__(Appointment)

    async def get_by_user(
        self, session: AsyncSession, user_id: int, status_filter: Optional[str] = None
    ) -> List[Appointment]:
        query = select(Appointment).where(Appointment.user_id == user_id)
        if status_filter:
            query = query.where(Appointment.status == status_filter)
        query = query.order_by(Appointment.appointment_datetime.asc())
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_by_doctor(
        self, session: AsyncSession, doctor_id: int, status_filter: Optional[str] = None
    ) -> List[Appointment]:
        query = select(Appointment).where(Appointment.doctor_id == doctor_id)
        if status_filter:
            query = query.where(Appointment.status == status_filter)
        query = query.order_by(Appointment.appointment_datetime.asc())
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_all_appointments(self, session: AsyncSession, limit: int = 100) -> List[Appointment]:
        result = await session.execute(
            select(Appointment).order_by(Appointment.appointment_datetime.desc()).limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_user_and_id(
        self, session: AsyncSession, user_id: int, appointment_id: int
    ) -> Optional[Appointment]:
        result = await session.execute(
            select(Appointment).where(
                Appointment.id == appointment_id,
                Appointment.user_id == user_id
            )
        )
        return result.scalars().first()

    async def get_by_id_for_actor(
        self, session: AsyncSession, appointment_id: int, user_id: int, role: str
    ) -> Optional[Appointment]:
        if role == "ROLE_ADMIN":
            return await self.get(session, appointment_id)
        if role == "ROLE_DOCTOR":
            result = await session.execute(
                select(Appointment).where(
                    Appointment.id == appointment_id,
                    or_(Appointment.doctor_id == user_id, Appointment.user_id == user_id)
                )
            )
            return result.scalars().first()
        return await self.get_by_user_and_id(session, user_id=user_id, appointment_id=appointment_id)

    async def check_slot_conflict(
        self,
        session: AsyncSession,
        doctor_id: Optional[int],
        doctor_name: str,
        appointment_datetime: datetime,
        exclude_appointment_id: Optional[int] = None
    ) -> Optional[Appointment]:
        active_statuses = ["Pending", "Confirmed", "upcoming", "scheduled"]
        cond = (
            Appointment.doctor_id == doctor_id
            if doctor_id is not None
            else Appointment.doctor_name == doctor_name
        )
        query = select(Appointment).where(
            and_(
                cond,
                Appointment.appointment_datetime == appointment_datetime,
                Appointment.status.in_(active_statuses)
            )
        )
        if exclude_appointment_id is not None:
            query = query.where(Appointment.id != exclude_appointment_id)
        result = await session.execute(query)
        return result.scalars().first()

    async def get_visits_for_actor(
        self, session: AsyncSession, user_id: int, role: str
    ) -> List[Visit]:
        query = select(Visit)
        if role == "ROLE_DOCTOR":
            query = query.where(Visit.doctor_id == user_id)
        elif role != "ROLE_ADMIN":
            query = query.where(Visit.patient_id == user_id)
        query = query.order_by(Visit.visit_date.desc())
        result = await session.execute(query)
        return list(result.scalars().all())

    async def upsert_visit_for_appointment(
        self,
        session: AsyncSession,
        appointment: Appointment,
        chief_complaint: Optional[str] = None,
        diagnosis_notes: Optional[str] = None,
        vital_signs: Optional[Dict[str, Any]] = None,
        status: Optional[str] = None
    ) -> Visit:
        result = await session.execute(
            select(Visit).where(Visit.appointment_id == appointment.id)
        )
        visit = result.scalars().first()
        appt_dt = appointment.appointment_datetime
        visit_date = appt_dt.date()
        visit_time = appt_dt.strftime("%I:%M %p")

        if visit is None:
            visit = Visit(
                appointment_id=appointment.id,
                patient_id=appointment.user_id,
                doctor_id=appointment.doctor_id,
                patient_name=appointment.patient_name or "Patient",
                doctor_name=appointment.doctor_name,
                visit_date=visit_date,
                visit_time=visit_time,
                chief_complaint=chief_complaint or appointment.notes,
                diagnosis_notes=diagnosis_notes,
                vital_signs=vital_signs,
                status=status or ("Completed" if appointment.status == "Completed" else "Scheduled")
            )
            session.add(visit)
        else:
            visit.visit_date = visit_date
            visit.visit_time = visit_time
            if chief_complaint is not None:
                visit.chief_complaint = chief_complaint
            if diagnosis_notes is not None:
                visit.diagnosis_notes = diagnosis_notes
            if vital_signs is not None:
                visit.vital_signs = vital_signs
            if status is not None:
                visit.status = status
            session.add(visit)

        await session.flush()
        await session.refresh(visit)
        return visit

    async def delete_appointment(
        self, session: AsyncSession, user_id: int, appointment_id: int
    ) -> bool:
        appt = await self.get_by_user_and_id(session, user_id, appointment_id)
        if not appt:
            return False
        await session.delete(appt)
        await session.flush()
        return True


appointment_repo = AppointmentRepository()
