from datetime import date, datetime
from typing import Optional, List
from sqlalchemy import (
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    Text,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship, Mapped, mapped_column

from backend.db.base import Base, utcnow


class Medication(Base):
    """Prescription and medication adherence entity (FR-04.1 - FR-04.4, FR-06.1 - FR-06.2)."""
    __tablename__ = "medications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    medication_name: Mapped[str] = mapped_column(String(150), nullable=False)
    dosage: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "500 mg", "1 puff"
    frequency: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "Twice daily"
    scheduled_time: Mapped[Optional[str]] = mapped_column(String(30), nullable=True, default="09:00 AM")
    duration: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    prescribing_doctor: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    today_status: Mapped[str] = mapped_column(String(20), default="Upcoming", nullable=False)  # Upcoming, Taken, Skipped
    last_action_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="medications")
    logs: Mapped[List["MedicationLog"]] = relationship(
        "MedicationLog",
        back_populates="medication",
        cascade="all, delete-orphan",
        order_by="MedicationLog.action_timestamp.desc()"
    )

    def __repr__(self) -> str:
        return f"<Medication id={self.id} user_id={self.user_id} name='{self.medication_name}'>"


class MedicationLog(Base):
    """Medication adherence activity history log."""
    __tablename__ = "medication_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    medication_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("medications.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    log_date: Mapped[date] = mapped_column(Date, nullable=False)
    scheduled_time: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # Taken, Skipped, Upcoming
    action_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, server_default=func.now())

    medication: Mapped["Medication"] = relationship("Medication", back_populates="logs")

    def __repr__(self) -> str:
        return f"<MedicationLog id={self.id} med_id={self.medication_id} status={self.status}>"
