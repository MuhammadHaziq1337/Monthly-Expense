from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    icon: str = Field(default="package", max_length=50)
    color: str = Field(default="#6B7280", pattern=r"^#[0-9A-Fa-f]{6}$")
    type: Literal["fixed", "variable"]
    transaction_type: Literal["expense", "income", "both"] = "expense"


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    icon: Optional[str] = Field(default=None, max_length=50)
    color: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    type: Optional[Literal["fixed", "variable"]] = None
    transaction_type: Optional[Literal["expense", "income", "both"]] = None


class CategoryResponse(CategoryBase):
    id: str
    user_id: Optional[str] = None
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryListResponse(BaseModel):
    categories: list[CategoryResponse]
    total: int
