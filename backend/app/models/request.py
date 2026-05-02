import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from app.core.database import Base


class Request(Base):
    __tablename__ = "requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    request_code = Column(String, unique=True, nullable=False)
    hospital_id = Column(UUID(as_uuid=True), ForeignKey("hospitals.id"), nullable=False)
    blood_bank_id = Column(UUID(as_uuid=True), ForeignKey("blood_banks.id"), nullable=False)
    blood_group = Column(String, nullable=False)
    units_required = Column(Integer, nullable=False)
    urgency = Column(String, default="medium", server_default=text("'medium'"))
    status = Column(String, default="pending", server_default=text("'pending'"))
    reject_reason = Column(String, nullable=True)
    patient_name = Column(String, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
