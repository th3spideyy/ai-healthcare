from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class LabParameter(BaseModel):
    test_name: str
    observed_value: str
    reference_range: str
    unit: str
    status: str = "Normal"  # Normal, High, Low, Elevated, Outside Reference Range, Unable to Interpret
    explanation: Optional[str] = None


class AIReportAnalysisStructured(BaseModel):
    report_summary: str
    important_findings: List[str] = []
    values_requiring_attention: List[LabParameter] = []
    normal_findings: List[LabParameter] = []
    possible_health_concerns: List[str] = []
    relevant_trends: List[str] = []
    terminology_explanations: List[Dict[str, str]] = []
    questions_for_doctor: List[str] = []
    suggested_next_steps: List[str] = []
    disclaimer: str = (
        "This AI analysis is strictly for informational and educational purposes. "
        "It is NOT a medical diagnosis, prescription, or substitute for professional medical advice. "
        "Always consult a qualified healthcare professional regarding your laboratory results."
    )


class ReportUploadResponse(BaseModel):
    report_id: int
    file_name: str
    report_type: Optional[str] = "Routine Clinical Panel"
    parsed_parameters: List[LabParameter]
    ai_summary: str
    doctor_discussion_points: List[str] = []
    ai_analysis_structured: Optional[AIReportAnalysisStructured] = None
    uploaded_at: datetime


class ReportListItem(BaseModel):
    id: int
    file_name: str
    report_type: Optional[str] = None
    uploaded_at: datetime
    status: str = "Reviewed"


class PatientHealthReportCreate(BaseModel):
    report_title: str = Field(default="Patient Health Profile Report", min_length=2, max_length=200)
    patient_name: str = Field(..., min_length=2, max_length=120)
    patient_email: str = Field(..., min_length=3, max_length=255)
    patient_phone: Optional[str] = None
    step_1_basic: Dict[str, Any] = Field(default_factory=dict)
    step_2_emergency: Dict[str, Any] = Field(default_factory=dict)
    step_3_medical_history: Dict[str, Any] = Field(default_factory=dict)
    step_4_allergies: Dict[str, Any] = Field(default_factory=dict)
    step_5_medications: Dict[str, Any] = Field(default_factory=dict)
    step_6_lifestyle: Dict[str, Any] = Field(default_factory=dict)
    step_7_vitals: Dict[str, Any] = Field(default_factory=dict)
    step_8_consent: Dict[str, Any] = Field(default_factory=dict)


class PatientHealthReportResponse(PatientHealthReportCreate):
    id: int
    user_id: int
    status: str = "Submitted"
    created_at: datetime
    updated_at: datetime
