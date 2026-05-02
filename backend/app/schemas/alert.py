from pydantic import BaseModel
from typing import Optional, Any
from uuid import UUID
from datetime import datetime


class AlertAccept(BaseModel):
    health_form_data: dict[str, Any]


class AlertResponse(BaseModel):
    id: UUID
    request_id: UUID
    blood_bank_id: Optional[UUID] = None
    donor_id: UUID
    blood_group: Optional[str] = None
    units_needed: int = 1
    hospital_name: Optional[str] = None
    patient_name: Optional[str] = None
    status: str
    health_form_data: Optional[dict] = None
    blood_bank_name: Optional[str] = None
    blood_bank_address: Optional[str] = None
    blood_bank_contact: Optional[str] = None
    blood_bank_lat: Optional[float] = None
    blood_bank_lng: Optional[float] = None
    distance_km: Optional[float] = None
    urgency: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
