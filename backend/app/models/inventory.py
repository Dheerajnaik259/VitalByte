import uuid
from sqlalchemy import Column, String, Integer, Float, ForeignKey, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from app.core.database import Base


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    blood_bank_id = Column(UUID(as_uuid=True), ForeignKey("blood_banks.id", ondelete="CASCADE"), nullable=False)
    blood_group = Column(String, nullable=False)
    units = Column(Integer, default=0, server_default=text("0"))
    updated_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))

    __table_args__ = (
        UniqueConstraint("blood_bank_id", "blood_group", name="uq_inventory_bb_group"),
    )
