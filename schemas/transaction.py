from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date, datetime
from decimal import Decimal


class TransactionBase(BaseModel):
    category_id: str
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    type: Literal["expense", "income"]
    description: Optional[str] = Field(default=None, max_length=255)
    transaction_date: date = Field(default_factory=date.today)


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    category_id: Optional[str] = None
    amount: Optional[Decimal] = Field(default=None, gt=0, decimal_places=2)
    type: Optional[Literal["expense", "income"]] = None
    description: Optional[str] = Field(default=None, max_length=255)
    transaction_date: Optional[date] = None


class TransactionResponse(TransactionBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    category_name: Optional[str] = None
    category_icon: Optional[str] = None
    category_color: Optional[str] = None

    class Config:
        from_attributes = True


class TransactionListResponse(BaseModel):
    transactions: list[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TransactionFilters(BaseModel):
    category_id: Optional[str] = None
    type: Optional[Literal["expense", "income"]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
