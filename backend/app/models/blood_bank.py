import uuid
from sqlalchemy import Column, String, Float, Boolean, ARRAY, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from app.core.database import Base


class BloodBank(Base):
    __tablename__ = "blood_banks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    name = Column(String, nullable=False)
    registration_id = Column(String, unique=True, nullable=False)
    address = Column(String)
    contact = Column(String)
    email = Column(String)
    license_number = Column(String)
    operating_hours = Column(String)
    services_offered = Column(ARRAY(String))
    lat = Column(Float)
    lng = Column(Float)
    is_active = Column(Boolean, default=True, server_default=text("true"))
    created_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))
