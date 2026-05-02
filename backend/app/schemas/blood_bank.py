from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class BloodBankCreate(BaseModel):
    name: str
    registration_id: str
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    operating_hours: Optional[str] = None
    services_offered: Optional[list[str]] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class BloodBankUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    operating_hours: Optional[str] = None
    services_offered: Optional[list[str]] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    is_active: Optional[bool] = None


class BloodBankResponse(BaseModel):
    id: UUID
    name: str
    registration_id: str
    address: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    license_number: Optional[str] = None
    operating_hours: Optional[str] = None
    services_offered: Optional[list[str]] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
