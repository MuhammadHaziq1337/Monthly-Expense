from fastapi import APIRouter, Depends, Query
from typing import Literal
from datetime import date
from core.auth import get_current_user, AuthenticatedUser
from schemas.analytics import (
    MonthlySummaryResponse,
    CategoryBreakdownResponse,
    SpendingTrendResponse,
    OverspentCategory,
    DashboardResponse
)
from services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await analytics_service.get_dashboard(user.user_id)


@router.get("/summary", response_model=MonthlySummaryResponse)
async def get_monthly_summary(
    month: date = Query(
        default=None,
        description="Month to get summary for (defaults to current month)"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    if month is None:
        month = date.today()
    return await analytics_service.get_monthly_summary(user.user_id, month)


@router.get("/breakdown", response_model=CategoryBreakdownResponse)
async def get_category_breakdown(
    month: date = Query(
        default=None,
        description="Month to get breakdown for (defaults to current month)"
    ),
    type: Literal["expense", "income"] = Query(
        default="expense",
        description="Transaction type to analyze"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    if month is None:
        month = date.today()
    return await analytics_service.get_category_breakdown(
        user.user_id, 
        month, 
        type
    )


@router.get("/trends", response_model=SpendingTrendResponse)
async def get_spending_trends(
    months: int = Query(
        default=6,
        ge=1,
        le=24,
        description="Number of months to include"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await analytics_service.get_spending_trends(user.user_id, months)


@router.get("/overspent", response_model=list[OverspentCategory])
async def get_overspent_categories(
    month: date = Query(
        default=None,
        description="Month to check (defaults to current month)"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    if month is None:
        month = date.today()
    return await analytics_service.get_overspent_categories(user.user_id, month)
