from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class DoctorPublicProfile(BaseModel):
    user_id: int
    doctor_code: str
    full_name: str
    email: Optional[str] = None
    specialization: str
    qualification: str
    experience_years: int
    consultation_fee: int
    clinic_name: str
    city: Optional[str] = None
    phone: Optional[str] = None
    availability: Optional[Dict[str, Any]] = None
    bio: Optional[str] = None
    is_available: bool = True


class AppointmentBase(BaseModel):
    doctor_id: Optional[int] = None
    doctor_name: str = Field(..., min_length=2, max_length=100)
    specialty: Optional[str] = None
    clinic_name: Optional[str] = None
    appointment_datetime: datetime
    notes: Optional[str] = None


class AppointmentCreate(AppointmentBase):
    pass


class AppointmentUpdate(BaseModel):
    doctor_name: Optional[str] = None
    specialty: Optional[str] = None
    clinic_name: Optional[str] = None
    appointment_datetime: Optional[datetime] = None
    status: Optional[str] = None  # Pending, Confirmed, Completed, Cancelled, Rejected
    notes: Optional[str] = None
    cancellation_reason: Optional[str] = None


class AppointmentResponse(AppointmentBase):
    id: int
    user_id: int
    patient_name: Optional[str] = None
    status: str = "Pending"
    cancellation_reason: Optional[str] = None


class VisitCreateOrUpdate(BaseModel):
    chief_complaint: Optional[str] = None
    diagnosis_notes: Optional[str] = None
    vital_signs: Optional[Dict[str, Any]] = None
    status: Optional[str] = "Scheduled"


class VisitResponse(BaseModel):
    id: int
    appointment_id: int
    patient_id: int
    doctor_id: Optional[int] = None
    patient_name: str
    doctor_name: str
    visit_date: date
    visit_time: str
    chief_complaint: Optional[str] = None
    diagnosis_notes: Optional[str] = None
    vital_signs: Optional[Dict[str, Any]] = None
    status: str = "Scheduled"
    created_at: datetime
