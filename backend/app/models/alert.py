import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP, JSONB
from app.core.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    request_id = Column(UUID(as_uuid=True), ForeignKey("requests.id", ondelete="CASCADE"), nullable=False)
    blood_bank_id = Column(UUID(as_uuid=True), ForeignKey("blood_banks.id"), nullable=True)
    donor_id = Column(UUID(as_uuid=True), ForeignKey("donors.id"), nullable=False)
    blood_group = Column(String)
    units_needed = Column(Integer, default=1)
    hospital_name = Column(String, nullable=True)
    patient_name = Column(String, nullable=True)
    status = Column(String, default="pending", server_default=text("'pending'"))
    health_form_data = Column(JSONB, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
    updated_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
