import uuid
from sqlalchemy import Column, String, Float, Integer, Boolean, Date, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from app.core.database import Base


class Donor(Base):
    __tablename__ = "donors"

    id = Column(UUID(as_uuid=True), primary_key=True)
    full_name = Column(String)
    phone = Column(String)
    blood_group = Column(String)
    hemoglobin = Column(Float)
    date_of_birth = Column(Date)
    gender = Column(String)
    weight = Column(Float)
    height = Column(Float)
    address_line1 = Column(String)
    address_line2 = Column(String)
    city = Column(String)
    state = Column(String)
    pincode = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    last_donation_date = Column(Date, nullable=True)
    medical_conditions = Column(String, nullable=True)
    aadhaar_number = Column(String, nullable=True)
    id_proof_type = Column(String, nullable=True)
    id_proof_number = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    organization = Column(String, nullable=True)
    marital_status = Column(String, nullable=True)
    is_available = Column(Boolean, default=True, server_default=text("true"))
    total_donations = Column(Integer, default=0, server_default=text("0"))
    created_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
