from fastapi import APIRouter, Depends, Query
from typing import Literal
from datetime import date
from decimal import Decimal
from core.auth import get_current_user, AuthenticatedUser
from schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionListResponse
)
from services.transaction_service import transaction_service

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("", response_model=TransactionListResponse)
async def get_transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category_id: str | None = Query(default=None),
    type: Literal["expense", "income"] | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    min_amount: Decimal | None = Query(default=None, ge=0),
    max_amount: Decimal | None = Query(default=None, ge=0),
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await transaction_service.get_transactions(
        user_id=user.user_id,
        page=page,
        page_size=page_size,
        category_id=category_id,
        type_filter=type,
        start_date=start_date,
        end_date=end_date,
        min_amount=float(min_amount) if min_amount else None,
        max_amount=float(max_amount) if max_amount else None
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await transaction_service.get_transaction(
        transaction_id, 
        user.user_id
    )


@router.post("", response_model=TransactionResponse, status_code=201)
async def create_transaction(
    data: TransactionCreate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await transaction_service.create_transaction(user.user_id, data)


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: str,
    data: TransactionUpdate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await transaction_service.update_transaction(
        transaction_id, 
        user.user_id, 
        data
    )


@router.delete("/{transaction_id}", status_code=204)
async def delete_transaction(
    transaction_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    await transaction_service.delete_transaction(transaction_id, user.user_id)
