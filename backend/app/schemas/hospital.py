from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class HospitalCreate(BaseModel):
    name: str
    registration_id: str
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    specialization: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class HospitalUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    specialization: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class HospitalResponse(BaseModel):
    id: UUID
    name: str
    registration_id: str
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    specialization: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    nearest_blood_bank_id: Optional[UUID] = None
    is_verified: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
