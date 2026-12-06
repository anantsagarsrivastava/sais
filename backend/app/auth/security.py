import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import get_settings

# Argon2id hasher with secure defaults (memory=65536 KiB, time_cost=3, parallelism=4)
_password_hasher = PasswordHasher()


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored Argon2 hash."""
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def needs_password_rehash(password_hash: str) -> bool:
    """Return True if the stored Argon2 hash should be upgraded on login."""
    return _password_hasher.check_needs_rehash(password_hash)


def create_jwt_token(
    subject: str,
    token_type: Literal["access", "refresh"],
    expires_delta: timedelta | None = None,
    extra_claims: Dict[str, Any] | None = None,
) -> str:
    """Create a signed JWT token with standard claims and explicit token type."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    if expires_delta is None:
        if token_type == "access":
            expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        else:
            expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

    payload: Dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_jwt_token(token: str, expected_type: Literal["access", "refresh"]) -> Dict[str, Any]:
    """Decode and validate a JWT token, ensuring expiry and token type match."""
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Unexpected token type.")
    if not payload.get("sub"):
        raise jwt.InvalidTokenError("Token subject missing.")
    return payload


def generate_reset_token() -> tuple[str, str]:
    """
    Generate a cryptographically random password reset token and its SHA-256 digest.
    Only the digest is persisted server-side; the raw token is sent to the user.
    """
    raw_token = secrets.token_urlsafe(32)
    token_hash = hash_reset_token(raw_token)
    return raw_token, token_hash


def hash_reset_token(raw_token: str) -> str:
    """Hash a raw password reset token with SHA-256 for safe lookup."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
