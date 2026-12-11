from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import MovementType


class EntryCreate(BaseModel):
    item_id: UUID
    quantity: int = Field(..., gt=0, description="Must be greater than zero")
    origin: Optional[str] = None
    notes: Optional[str] = None


class WithdrawalCreate(BaseModel):
    item_id: UUID
    quantity: int = Field(..., gt=0, description="Must be greater than zero")
    authorizer_id: UUID
    notes: Optional[str] = Field(None, description="Cohort / purpose of withdrawal")


class TransferCreate(BaseModel):
    item_id: UUID
    quantity: int = Field(..., gt=0)
    destination: str = Field(..., min_length=1)
    authorizer_id: Optional[UUID] = None
    notes: Optional[str] = None


class MovementRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    item_id: UUID
    type: MovementType
    quantity: int
    origin: Optional[str]
    destination: Optional[str]
    user_id: UUID
    authorizer_id: Optional[UUID]
    notes: Optional[str]
    occurred_at: datetime
