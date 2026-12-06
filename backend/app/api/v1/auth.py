from fastapi import APIRouter, Depends, status

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord, UserRepository, get_user_repository
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.services import auth_service

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    repo: UserRepository = Depends(get_user_repository),
) -> TokenResponse:
    """Register a new farmer account and return access + refresh JWT tokens."""
    return auth_service.register_user(payload, repo)


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    repo: UserRepository = Depends(get_user_repository),
) -> TokenResponse:
    """Authenticate an existing user via email and password."""
    return auth_service.authenticate_user(payload, repo)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    payload: RefreshTokenRequest,
    repo: UserRepository = Depends(get_user_repository),
) -> TokenResponse:
    """Issue a new access token using a valid refresh token."""
    return auth_service.refresh_access_token(payload.refresh_token, repo)


@router.post("/logout", response_model=MessageResponse)
def logout(
    _current_user: UserRecord = Depends(get_current_user),
) -> MessageResponse:
    """Confirm authenticated logout (stateless JWT client discard)."""
    return MessageResponse(message="Logged out successfully.")


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(
    payload: ForgotPasswordRequest,
    repo: UserRepository = Depends(get_user_repository),
) -> MessageResponse:
    """Generate a timed reset token and dispatch email when SMTP is configured."""
    return auth_service.request_password_reset(payload, repo)


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(
    payload: ResetPasswordRequest,
    repo: UserRepository = Depends(get_user_repository),
) -> MessageResponse:
    """Reset user password using a valid, unexpired reset token."""
    return auth_service.reset_password(payload, repo)
