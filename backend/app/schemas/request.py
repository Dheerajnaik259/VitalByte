from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class RequestCreate(BaseModel):
    hospital_id: UUID
    blood_group: str
    units_required: int
    urgency: str = "medium"
    patient_name: Optional[str] = None


class RequestUpdate(BaseModel):
    status: Optional[str] = None
    reject_reason: Optional[str] = None


class RequestResponse(BaseModel):
    id: UUID
    request_code: str
    hospital_id: UUID
    blood_bank_id: UUID
    blood_group: str
    units_required: int
    urgency: str
    status: str
    reject_reason: Optional[str] = None
    patient_name: Optional[str] = None
    hospital_name: Optional[str] = None
    blood_bank_name: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
