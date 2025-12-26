from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class ProfileBase(BaseModel):
    full_name: Optional[str] = None
    monthly_salary: Decimal = Field(default=Decimal("0"), ge=0)
    currency: str = Field(default="PKR", max_length=3)


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    monthly_salary: Optional[Decimal] = Field(default=None, ge=0)
    currency: Optional[str] = Field(default=None, max_length=3)


class ProfileResponse(ProfileBase):
    id: str
    email: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
