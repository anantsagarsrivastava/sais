from datetime import datetime, timedelta, timezone
import uuid
import jwt
from fastapi import HTTPException, status

from app.auth.security import (
    create_jwt_token,
    decode_jwt_token,
    generate_reset_token,
    hash_password,
    hash_reset_token,
    needs_password_rehash,
    verify_password,
)
from app.auth.store import UserRecord, UserRepository
from app.core.config import get_settings
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserProfileResponse,
    UserProfileUpdate,
)
from app.services.email_service import send_password_reset_email


def to_profile_response(user: UserRecord) -> UserProfileResponse:
    """Convert internal UserRecord to safe public schema (never exposing password_hash)."""
    return UserProfileResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone_number=user.phone_number,
        location=user.location,
        is_active=user.is_active,
        primary_state=user.primary_state,
        primary_district=user.primary_district,
        preferred_units=user.preferred_units if user.preferred_units in ("metric", "imperial") else "metric",
        experience_years=user.experience_years,
        bio=user.bio,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


def _issue_tokens(user: UserRecord, remember_me: bool = False) -> TokenResponse:
    settings = get_settings()
    access_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    refresh_days = 30 if remember_me else settings.REFRESH_TOKEN_EXPIRE_DAYS

    access_token = create_jwt_token(
        subject=user.id,
        token_type="access",
        expires_delta=timedelta(minutes=access_minutes),
        extra_claims={"email": user.email},
    )
    refresh_token = create_jwt_token(
        subject=user.id,
        token_type="refresh",
        expires_delta=timedelta(days=refresh_days),
    )
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in_minutes=access_minutes,
        user=to_profile_response(user),
    )


def register_user(payload: RegisterRequest, repo: UserRepository) -> TokenResponse:
    """Register a new farmer account after validating email uniqueness."""
    normalized_email = payload.email.strip().lower()
    if repo.get_by_email(normalized_email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email address already exists.",
        )

    user = UserRecord(
        id=str(uuid.uuid4()),
        full_name=payload.full_name,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        phone_number=payload.phone_number,
        location=payload.location,
    )
    created = repo.create(user)
    return _issue_tokens(created, remember_me=False)


def authenticate_user(payload: LoginRequest, repo: UserRepository) -> TokenResponse:
    """Authenticate credentials and issue access + refresh JWT tokens."""
    normalized_email = payload.email.strip().lower()
    user = repo.get_by_email(normalized_email)
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email address or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive.",
        )

    if needs_password_rehash(user.password_hash):
        user.password_hash = hash_password(payload.password)
        user = repo.update(user)

    return _issue_tokens(user, remember_me=payload.remember_me)


def refresh_access_token(refresh_token: str, repo: UserRepository) -> TokenResponse:
    """Rotate access & refresh tokens from a valid refresh JWT."""
    try:
        decoded = decode_jwt_token(refresh_token, expected_type="refresh")
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token expired. Please sign in again.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token.",
        )

    user = repo.get_by_id(decoded["sub"])
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account no longer available.",
        )
    return _issue_tokens(user, remember_me=False)


def request_password_reset(
    payload: ForgotPasswordRequest, repo: UserRepository
) -> MessageResponse:
    """Create a timed password reset token and dispatch via configured email service."""
    settings = get_settings()
    user = repo.get_by_email(payload.email.strip().lower())
    if user is None:
        # Generic response avoids revealing whether an email is registered
        return MessageResponse(
            message="If an account with that email exists, password reset instructions have been prepared."
        )

    raw_token, token_hash = generate_reset_token()
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
    )
    user.reset_token_hash = token_hash
    user.reset_token_expires_at = expires_at.isoformat()
    repo.update(user)

    delivery = send_password_reset_email(user.email, raw_token)
    if delivery["delivery_mode"] == "development_console":
        return MessageResponse(
            message=(
                "SMTP email is not configured in development mode. "
                "Use the generated development reset token below (or configure SMTP in .env)."
            ),
            dev_reset_token=delivery["dev_token"],
            email_delivery_mode="development_console",
        )

    return MessageResponse(
        message="If an account with that email exists, password reset instructions have been sent.",
        email_delivery_mode="smtp",
    )


def reset_password(payload: ResetPasswordRequest, repo: UserRepository) -> MessageResponse:
    """Validate reset token expiry and update the user's password hash."""
    token_hash = hash_reset_token(payload.token.strip())
    user = repo.get_by_reset_token_hash(token_hash)
    if user is None or not user.reset_token_expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token.",
        )

    expires_at = datetime.fromisoformat(user.reset_token_expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset token has expired. Please request a new one.",
        )

    user.password_hash = hash_password(payload.new_password)
    user.reset_token_hash = None
    user.reset_token_expires_at = None
    repo.update(user)

    return MessageResponse(message="Your password has been updated. You can now sign in.")


def update_user_profile(
    user: UserRecord, payload: UserProfileUpdate, repo: UserRepository
) -> UserProfileResponse:
    """Update editable account and farmer profile attributes for the current user."""
    updates = payload.model_dump(exclude_unset=True)
    for field_name, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(user, field_name, value)
    updated = repo.update(user)
    return to_profile_response(updated)
