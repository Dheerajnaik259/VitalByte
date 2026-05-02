import uuid
from sqlalchemy import Column, String, Float, Boolean, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from app.core.database import Base


class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    name = Column(String, nullable=False)
    registration_id = Column(String, unique=True, nullable=False)
    address = Column(String)
    contact = Column(String)
    email = Column(String)
    license_number = Column(String)
    specialization = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    nearest_blood_bank_id = Column(UUID(as_uuid=True), ForeignKey("blood_banks.id"), nullable=True)
    is_verified = Column(Boolean, default=True, server_default=text("true"))
    created_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
