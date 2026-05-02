from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime, date


class DonorCreate(BaseModel):
    full_name: str
    phone: Optional[str] = None
    blood_group: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None


class DonorUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    blood_group: Optional[str] = None
    hemoglobin: Optional[float] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    medical_conditions: Optional[str] = None
    aadhaar_number: Optional[str] = None
    id_proof_type: Optional[str] = None
    id_proof_number: Optional[str] = None
    occupation: Optional[str] = None
    organization: Optional[str] = None
    marital_status: Optional[str] = None


class DonorResponse(BaseModel):
    id: UUID
    full_name: Optional[str] = None
    phone: Optional[str] = None
    blood_group: Optional[str] = None
    hemoglobin: Optional[float] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    last_donation_date: Optional[date] = None
    medical_conditions: Optional[str] = None
    aadhaar_number: Optional[str] = None
    id_proof_type: Optional[str] = None
    id_proof_number: Optional[str] = None
    occupation: Optional[str] = None
    organization: Optional[str] = None
    marital_status: Optional[str] = None
    is_available: bool = True
    total_donations: int = 0
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
