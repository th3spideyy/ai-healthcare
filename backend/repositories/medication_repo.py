from datetime import date, datetime, timezone
from typing import Optional, List, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.models.medication import Medication, MedicationLog
from backend.repositories.base import BaseRepository


class MedicationRepository(BaseRepository[Medication]):
    """Repository managing user prescriptions and daily adherence statuses."""

    def __init__(self):
        super().__init__(Medication)

    async def get_by_user(
        self, session: AsyncSession, user_id: int, active_only: bool = True
    ) -> List[Medication]:
        query = select(Medication).where(Medication.user_id == user_id)
        if active_only:
            query = query.where(Medication.is_active.is_(True))
        query = query.order_by(Medication.start_date.desc())
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_by_user_and_id(
        self, session: AsyncSession, user_id: int, medication_id: int
    ) -> Optional[Medication]:
        result = await session.execute(
            select(Medication).where(
                Medication.id == medication_id,
                Medication.user_id == user_id
            )
        )
        return result.scalars().first()

    async def toggle_status(
        self,
        session: AsyncSession,
        user_id: int,
        medication_id: int,
        new_status: str,
        log_date: Optional[date] = None
    ) -> Optional[Medication]:
        med = await self.get_by_user_and_id(session, user_id, medication_id)
        if not med:
            return None
        now_ts = datetime.now(timezone.utc)
        med.today_status = new_status
        med.last_action_at = now_ts
        session.add(med)

        log_entry = MedicationLog(
            medication_id=med.id,
            user_id=user_id,
            log_date=log_date or date.today(),
            scheduled_time=med.scheduled_time,
            status=new_status,
            action_timestamp=now_ts
        )
        session.add(log_entry)
        await session.flush()
        await session.refresh(med)
        return med

    async def get_logs_by_user(
        self, session: AsyncSession, user_id: int, limit: int = 50
    ) -> List[MedicationLog]:
        result = await session.execute(
            select(MedicationLog)
            .where(MedicationLog.user_id == user_id)
            .order_by(MedicationLog.action_timestamp.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def delete_medication(
        self, session: AsyncSession, user_id: int, medication_id: int
    ) -> bool:
        med = await self.get_by_user_and_id(session, user_id, medication_id)
        if not med:
            return False
        await session.delete(med)
        await session.flush()
        return True


medication_repo = MedicationRepository()
