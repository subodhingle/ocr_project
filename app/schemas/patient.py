"""Patient schemas."""
from pydantic import BaseModel, Field
from datetime import datetime
from app.models.base import Gender


class PatientCreate(BaseModel):
    """Patient creation schema."""
    patient_id: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., gt=0, lt=150)
    gender: Gender
    phone: str | None = Field(None, max_length=20)
    address: str | None = Field(None, max_length=255)


class PatientUpdate(BaseModel):
    """Patient update schema."""
    name: str | None = Field(None, min_length=1, max_length=100)
    age: int | None = Field(None, gt=0, lt=150)
    gender: Gender | None = None
    phone: str | None = Field(None, max_length=20)
    address: str | None = Field(None, max_length=255)


class PatientResponse(BaseModel):
    """Patient response schema."""
    id: int
    patient_id: str
    name: str
    age: int
    gender: Gender
    phone: str | None
    address: str | None
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
