from typing import Optional, List, Dict, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.models.report import MedicalReport, PatientHealthReport
from backend.repositories.base import BaseRepository


class ReportRepository(BaseRepository[MedicalReport]):
    """Repository managing PDF medical reports and lab parameter extractions."""

    def __init__(self):
        super().__init__(MedicalReport)

    async def get_by_user(
        self, session: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
    ) -> List[MedicalReport]:
        result = await session.execute(
            select(MedicalReport)
            .where(MedicalReport.user_id == user_id)
            .order_by(MedicalReport.uploaded_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_by_user_and_id(
        self, session: AsyncSession, user_id: int, report_id: int
    ) -> Optional[MedicalReport]:
        result = await session.execute(
            select(MedicalReport).where(
                MedicalReport.id == report_id,
                MedicalReport.user_id == user_id
            )
        )
        return result.scalars().first()

    async def create_report(
        self,
        session: AsyncSession,
        user_id: int,
        file_name: str,
        file_path: str,
        report_type: Optional[str] = None,
        extracted_raw_text: Optional[str] = None,
        parsed_parameters: Optional[List[Dict[str, Any]]] = None,
        ai_summary: Optional[str] = None,
        doctor_discussion_points: Optional[List[str]] = None,
        ai_analysis_structured: Optional[Dict[str, Any]] = None,
    ) -> MedicalReport:
        report = MedicalReport(
            user_id=user_id,
            file_name=file_name,
            file_path=file_path,
            report_type=report_type,
            extracted_raw_text=extracted_raw_text,
            parsed_parameters=parsed_parameters,
            ai_summary=ai_summary,
            doctor_discussion_points=doctor_discussion_points,
            ai_analysis_structured=ai_analysis_structured,
            status="Reviewed"
        )
        session.add(report)
        await session.flush()
        await session.refresh(report)
        return report

    async def delete_report(
        self, session: AsyncSession, user_id: int, report_id: int
    ) -> bool:
        report = await self.get_by_user_and_id(session, user_id, report_id)
        if not report:
            return False
        await session.delete(report)
        await session.flush()
        return True

    async def create_health_report(
        self,
        session: AsyncSession,
        user_id: int,
        data: Dict[str, Any],
    ) -> PatientHealthReport:
        health_report = PatientHealthReport(
            user_id=user_id,
            report_title=data.get("report_title", "Patient Health Profile Report"),
            patient_name=data["patient_name"],
            patient_email=data["patient_email"],
            patient_phone=data.get("patient_phone"),
            step_1_basic=data.get("step_1_basic", {}),
            step_2_emergency=data.get("step_2_emergency", {}),
            step_3_medical_history=data.get("step_3_medical_history", {}),
            step_4_allergies=data.get("step_4_allergies", {}),
            step_5_medications=data.get("step_5_medications", {}),
            step_6_lifestyle=data.get("step_6_lifestyle", {}),
            step_7_vitals=data.get("step_7_vitals", {}),
            step_8_consent=data.get("step_8_consent", {}),
            status="Submitted",
        )
        session.add(health_report)
        await session.flush()
        await session.refresh(health_report)
        return health_report

    async def get_health_reports_by_user(
        self, session: AsyncSession, user_id: int, limit: int = 50
    ) -> List[PatientHealthReport]:
        result = await session.execute(
            select(PatientHealthReport)
            .where(PatientHealthReport.user_id == user_id)
            .order_by(PatientHealthReport.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_health_report_by_user_and_id(
        self, session: AsyncSession, user_id: int, health_report_id: int
    ) -> Optional[PatientHealthReport]:
        result = await session.execute(
            select(PatientHealthReport).where(
                PatientHealthReport.id == health_report_id,
                PatientHealthReport.user_id == user_id
            )
        )
        return result.scalars().first()

    async def delete_health_report(
        self, session: AsyncSession, user_id: int, health_report_id: int
    ) -> bool:
        rec = await self.get_health_report_by_user_and_id(session, user_id, health_report_id)
        if not rec:
            return False
        await session.delete(rec)
        await session.flush()
        return True


report_repo = ReportRepository()
