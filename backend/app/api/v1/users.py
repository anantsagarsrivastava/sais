from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord, UserRepository, get_user_repository
from app.schemas.auth import UserProfileResponse, UserProfileUpdate
from app.services import auth_service

router = APIRouter()


@router.get("/me", response_model=UserProfileResponse)
def get_my_profile(
    current_user: UserRecord = Depends(get_current_user),
) -> UserProfileResponse:
    """Return the authenticated user's profile."""
    return auth_service.to_profile_response(current_user)


@router.put("/me", response_model=UserProfileResponse)
def update_my_profile(
    payload: UserProfileUpdate,
    current_user: UserRecord = Depends(get_current_user),
    repo: UserRepository = Depends(get_user_repository),
) -> UserProfileResponse:
    """Update the authenticated user's own account and farmer profile fields."""
    return auth_service.update_user_profile(current_user, payload, repo)
