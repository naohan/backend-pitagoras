from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CareerBase(BaseModel):
    university_id: int
    code: str = Field(..., max_length=30)
    name: str = Field(..., max_length=150)
    is_active: bool = True


class CareerCreate(CareerBase):
    pass


class CareerUpdate(BaseModel):
    university_id: int | None = None
    code: str | None = Field(default=None, max_length=30)
    name: str | None = Field(default=None, max_length=150)
    is_active: bool | None = None


class CareerResponse(CareerBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
