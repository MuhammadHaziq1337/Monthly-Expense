from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class BudgetBase(BaseModel):
    category_id: str
    amount: Decimal = Field(..., ge=0, decimal_places=2)
    month: date  # First day of month


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    amount: Decimal = Field(..., ge=0, decimal_places=2)


class BudgetResponse(BudgetBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    category_name: Optional[str] = None
    category_icon: Optional[str] = None
    category_color: Optional[str] = None

    class Config:
        from_attributes = True


class BudgetListResponse(BaseModel):
    budgets: list[BudgetResponse]
    total: int
    month: date


class BudgetVsActual(BaseModel):
    category_id: str
    category_name: str
    icon: str
    color: str
    budget_amount: Decimal
    spent_amount: Decimal
    remaining: Decimal
    percentage_used: Decimal
    is_overspent: bool


class BudgetVsActualResponse(BaseModel):
    month: date
    items: list[BudgetVsActual]
    total_budgeted: Decimal
    total_spent: Decimal
    total_remaining: Decimal


class CopyBudgetsRequest(BaseModel):
    source_month: date
    target_month: date
