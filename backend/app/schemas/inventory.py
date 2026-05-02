from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class InventoryResponse(BaseModel):
    id: UUID
    blood_bank_id: UUID
    blood_group: str
    units: int
    status_label: Optional[str] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InventoryUpdate(BaseModel):
    units: int
