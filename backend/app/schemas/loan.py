from datetime import date, datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import LoanStatus


class LoanCreate(BaseModel):
    item_id: UUID
    receiver_id: UUID
    deliverer_id: UUID
    authorizer_id: UUID
    planned_return_date: date = Field(..., description="Must be today or later")

    @model_validator(mode="after")
    def return_date_not_in_past(self) -> "LoanCreate":
        if self.planned_return_date < date.today():
            raise ValueError("planned_return_date must be today or a future date")
        return self


class ReturnCreate(BaseModel):
    actual_return_date: date = Field(default_factory=date.today)
    return_condition: str = Field(..., min_length=1, description="Physical condition at return (RN-04)")
    notes: Optional[str] = None


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    item_id: UUID
    receiver_id: UUID
    deliverer_id: UUID
    authorizer_id: UUID
    planned_return_date: date
    actual_return_date: Optional[date]
    return_condition: Optional[str]
    status: LoanStatus
    movement_id: UUID
    created_at: datetime
