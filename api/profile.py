from fastapi import APIRouter, Depends
from core.auth import get_current_user, AuthenticatedUser
from schemas.profile import ProfileUpdate, ProfileResponse
from services.profile_service import profile_service

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=ProfileResponse)
async def get_profile(
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await profile_service.get_profile(user.user_id)


@router.patch("", response_model=ProfileResponse)
async def update_profile(
    data: ProfileUpdate,
    user: AuthenticatedUser = Depends(get_current_user)
):
    return await profile_service.update_profile(user.user_id, data)
