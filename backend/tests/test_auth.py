from datetime import datetime, timedelta, timezone
import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import ValidationError
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import auth as auth_router
from app.api.v1 import users as users_router
from app.auth.dependencies import get_current_user
from app.auth.security import (
    create_jwt_token,
    decode_jwt_token,
    hash_password,
    verify_password,
)
from app.auth.store import SqlAlchemyUserRepository
from app.db.base import Base
import app.models  # noqa: F401
from app.main import app
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserProfileUpdate,
)


@pytest.fixture
def db_session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)

    @event.listens_for(engine, "connect")
    def enable_fk(dbapi_conn, _conn_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def repo(db_session: Session) -> SqlAlchemyUserRepository:
    return SqlAlchemyUserRepository(db_session)


def _sample_register_payload(email: str = "farmer@example.com") -> RegisterRequest:
    return RegisterRequest(
        full_name="Aarav Patel",
        email=email,
        password="Password123",
        confirm_password="Password123",
        phone_number="+91 9876543210",
        location="Anand, Gujarat",
    )


def test_openapi_routes_registered():
    schema = app.openapi()
    paths = schema["paths"]
    assert "/api/v1/health" in paths
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/refresh" in paths
    assert "/api/v1/auth/logout" in paths
    assert "/api/v1/auth/forgot-password" in paths
    assert "/api/v1/auth/reset-password" in paths
    assert "/api/v1/users/me" in paths


def test_argon2_hashing_and_jwt_token_validation():
    hashed = hash_password("SecretFarm99")
    assert hashed != "SecretFarm99"
    assert hashed.startswith("$argon2")
    assert verify_password("SecretFarm99", hashed) is True
    assert verify_password("WrongPass99", hashed) is False

    access = create_jwt_token("user-1", "access")
    refresh = create_jwt_token("user-1", "refresh")
    assert decode_jwt_token(access, "access")["sub"] == "user-1"
    assert decode_jwt_token(refresh, "refresh")["sub"] == "user-1"

    with pytest.raises(jwt.InvalidTokenError):
        decode_jwt_token(refresh, "access")

    expired = create_jwt_token("user-1", "access", expires_delta=timedelta(seconds=-5))
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_jwt_token(expired, "access")


def test_register_validation_and_email_uniqueness(repo: SqlAlchemyUserRepository):
    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Test",
            email="test@example.com",
            password="short",
            confirm_password="short",
            phone_number="9876543210",
            location="Pune",
        )

    res = auth_router.register(_sample_register_payload(), repo=repo)
    assert res.user.email == "farmer@example.com"
    assert res.access_token
    assert res.refresh_token

    with pytest.raises(HTTPException) as exc:
        auth_router.register(_sample_register_payload(), repo=repo)
    assert exc.value.status_code == 409


def test_login_protected_dependency_profile_refresh_logout(repo: SqlAlchemyUserRepository):
    auth_router.register(_sample_register_payload(), repo=repo)

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=None, repo=repo)
    assert exc.value.status_code == 401

    with pytest.raises(HTTPException) as exc:
        auth_router.login(
            LoginRequest(email="farmer@example.com", password="WrongPassword9", remember_me=False),
            repo=repo,
        )
    assert exc.value.status_code == 401

    tokens = auth_router.login(
        LoginRequest(email="farmer@example.com", password="Password123", remember_me=True),
        repo=repo,
    )
    creds = HTTPAuthorizationCredentials(scheme="Bearer", credentials=tokens.access_token)
    current_user = get_current_user(credentials=creds, repo=repo)
    assert current_user.email == "farmer@example.com"

    profile = users_router.get_my_profile(current_user=current_user)
    assert profile.full_name == "Aarav Patel"

    updated = users_router.update_my_profile(
        UserProfileUpdate(primary_state="Gujarat", primary_district="Anand", experience_years=8),
        current_user=current_user,
        repo=repo,
    )
    assert updated.primary_state == "Gujarat"
    assert updated.experience_years == 8

    refreshed = auth_router.refresh_token(
        RefreshTokenRequest(refresh_token=tokens.refresh_token), repo=repo
    )
    assert refreshed.access_token

    logout_res = auth_router.logout(_current_user=current_user)
    assert "logged out" in logout_res.message.lower()


def test_forgot_and_reset_password_flow(repo: SqlAlchemyUserRepository):
    auth_router.register(_sample_register_payload(), repo=repo)

    forgot = auth_router.forgot_password(
        ForgotPasswordRequest(email="farmer@example.com"), repo=repo
    )
    assert forgot.dev_reset_token

    reset_res = auth_router.reset_password(
        ResetPasswordRequest(
            token=forgot.dev_reset_token,
            new_password="NewPassword456",
            confirm_password="NewPassword456",
        ),
        repo=repo,
    )
    assert "updated" in reset_res.message.lower()

    with pytest.raises(HTTPException) as exc:
        auth_router.login(
            LoginRequest(email="farmer@example.com", password="Password123", remember_me=False),
            repo=repo,
        )
    assert exc.value.status_code == 401

    good = auth_router.login(
        LoginRequest(email="farmer@example.com", password="NewPassword456", remember_me=False),
        repo=repo,
    )
    assert good.user.email == "farmer@example.com"

    forgot2 = auth_router.forgot_password(
        ForgotPasswordRequest(email="farmer@example.com"), repo=repo
    )
    user = repo.get_by_email("farmer@example.com")
    assert user is not None
    user.reset_token_expires_at = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
    repo.update(user)

    with pytest.raises(HTTPException) as exc:
        auth_router.reset_password(
            ResetPasswordRequest(
                token=forgot2.dev_reset_token or "",
                new_password="AnotherPass789",
                confirm_password="AnotherPass789",
            ),
            repo=repo,
        )
    assert exc.value.status_code == 400
