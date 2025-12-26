from pydantic import BaseModel
from typing import Optional
from datetime import date
from decimal import Decimal


class MonthlySummary(BaseModel):
    month: date
    total_income: Decimal
    total_expenses: Decimal
    net_savings: Decimal
    savings_rate: Decimal


class MonthlySummaryResponse(BaseModel):
    current_month: MonthlySummary
    previous_month: Optional[MonthlySummary] = None
    income_change_percent: Optional[Decimal] = None
    expense_change_percent: Optional[Decimal] = None


class CategoryBreakdown(BaseModel):
    category_id: Optional[str] = None
    category_name: str
    icon: str
    color: str
    total_amount: Decimal
    transaction_count: int
    percentage: Decimal


class CategoryBreakdownResponse(BaseModel):
    month: date
    type: str  # expense or income
    items: list[CategoryBreakdown]
    total: Decimal


class SpendingTrend(BaseModel):
    month: date
    income: Decimal
    expenses: Decimal
    savings: Decimal


class SpendingTrendResponse(BaseModel):
    trends: list[SpendingTrend]
    months_count: int


class OverspentCategory(BaseModel):
    category_name: str
    icon: str
    budget_amount: Decimal
    spent_amount: Decimal
    overspent_by: Decimal


class DashboardResponse(BaseModel):
    summary: MonthlySummary
    overspent_categories: list[OverspentCategory]
    top_expenses: list[CategoryBreakdown]
    recent_transactions_count: int
