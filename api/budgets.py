from fastapi import APIRouter, Depends, Query
from datetime import date
from core.auth import get_current_user, AuthenticatedUser
from schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse,
    BudgetListResponse,
    BudgetVsActualResponse,
    CopyBudgetsRequest
)
from services.budget_service import budget_service

router = APIRouter(prefix="/budgets", tags=["Budgets"])


@router.get("", response_model=BudgetListResponse)
async def get_budgets(
    month: date = Query(
        default=None,
        description="Month to get budgets for (defaults to current month)"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    if month is None:
        month = date.today()
    return await budget_service.get_budgets(user.user_id, month)


@router.get("/vs-actual", response_model=BudgetVsActualResponse)
async def get_budget_vs_actual(
    month: date = Query(
        default=None,
        description="Month to compare (defaults to current month)"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    if month is None:
        month = date.today()
    return await budget_service.get_budget_vs_actual(user.user_id, month)


@router.get("/{budget_id}", response_model=BudgetResponse)
async def get_budget(
    budget_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await budget_service.get_budget(budget_id, user.user_id)


@router.post("", response_model=BudgetResponse, status_code=201)
async def create_or_update_budget(
    data: BudgetCreate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await budget_service.create_or_update_budget(user.user_id, data)


@router.patch("/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: str,
    data: BudgetUpdate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await budget_service.update_budget(budget_id, user.user_id, data)


@router.delete("/{budget_id}", status_code=204)
async def delete_budget(
    budget_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    await budget_service.delete_budget(budget_id, user.user_id)


@router.post("/copy", status_code=200)
async def copy_budgets(
    data: CopyBudgetsRequest,
    user: AuthenticatedUser = Depends(get_current_user)
):
    copied = await budget_service.copy_budgets(
        user.user_id, 
        data.source_month, 
        data.target_month
    )
    return {"copied": copied, "message": f"Copied {copied} budgets"}
