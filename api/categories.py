from fastapi import APIRouter, Depends, Query
from typing import Literal
from core.auth import get_current_user, AuthenticatedUser
from schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryListResponse
)
from services.category_service import category_service

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=CategoryListResponse)
async def get_categories(
    transaction_type: Literal["expense", "income", "both"] | None = Query(
        default=None,
        description="Filter by transaction type"
    ),
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await category_service.get_categories(
        user.user_id, 
        transaction_type
    )


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await category_service.get_category(category_id, user.user_id)


@router.post("", response_model=CategoryResponse, status_code=201)
async def create_category(
    data: CategoryCreate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await category_service.create_category(user.user_id, data)


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: str,
    data: CategoryUpdate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await category_service.update_category(
        category_id, 
        user.user_id, 
        data
    )


@router.delete("/{category_id}", status_code=204)
async def delete_category(
    category_id: str,
    user: AuthenticatedUser = Depends(get_current_user)
):
    await category_service.delete_category(category_id, user.user_id)
