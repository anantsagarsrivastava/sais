from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Optional, Protocol
import uuid
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.models.user import FarmerProfile, User


@dataclass
class UserRecord:
    """Domain representation of a farmer user account and profile metadata."""

    id: str
    full_name: str
    email: str
    password_hash: str
    phone_number: str
    location: str
    is_active: bool = True
    primary_state: Optional[str] = None
    primary_district: Optional[str] = None
    preferred_units: str = "metric"
    experience_years: Optional[int] = None
    bio: Optional[str] = None
    reset_token_hash: Optional[str] = None
    reset_token_expires_at: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class UserRepository(Protocol):
    """Repository interface for user persistence."""

    def get_by_id(self, user_id: str) -> Optional[UserRecord]: ...
    def get_by_email(self, email: str) -> Optional[UserRecord]: ...
    def get_by_reset_token_hash(self, token_hash: str) -> Optional[UserRecord]: ...
    def create(self, user: UserRecord) -> UserRecord: ...
    def update(self, user: UserRecord) -> UserRecord: ...


def _orm_to_record(user: User) -> UserRecord:
    profile = user.profile
    return UserRecord(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        password_hash=user.password_hash,
        phone_number=user.phone_number,
        location=user.location,
        is_active=user.is_active,
        primary_state=profile.primary_state if profile else None,
        primary_district=profile.primary_district if profile else None,
        preferred_units=profile.preferred_units if profile else "metric",
        experience_years=profile.experience_years if profile else None,
        bio=profile.bio if profile else None,
        reset_token_hash=user.reset_token_hash,
        reset_token_expires_at=(
            user.reset_token_expires_at.isoformat() if user.reset_token_expires_at else None
        ),
        created_at=user.created_at.isoformat(),
        updated_at=user.updated_at.isoformat(),
    )


class SqlAlchemyUserRepository:
    """PostgreSQL-backed user repository using SQLAlchemy 2.0 ORM."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, user_id: str) -> Optional[UserRecord]:
        stmt = (
            select(User)
            .options(joinedload(User.profile))
            .where(User.id == user_id)
        )
        user = self._db.execute(stmt).scalar_one_or_none()
        return _orm_to_record(user) if user else None

    def get_by_email(self, email: str) -> Optional[UserRecord]:
        normalized = email.strip().lower()
        stmt = (
            select(User)
            .options(joinedload(User.profile))
            .where(User.email == normalized)
        )
        user = self._db.execute(stmt).scalar_one_or_none()
        return _orm_to_record(user) if user else None

    def get_by_reset_token_hash(self, token_hash: str) -> Optional[UserRecord]:
        stmt = (
            select(User)
            .options(joinedload(User.profile))
            .where(User.reset_token_hash == token_hash)
        )
        user = self._db.execute(stmt).scalar_one_or_none()
        return _orm_to_record(user) if user else None

    def create(self, user: UserRecord) -> UserRecord:
        user_id = user.id or str(uuid.uuid4())
        orm_user = User(
            id=user_id,
            full_name=user.full_name,
            email=user.email.strip().lower(),
            password_hash=user.password_hash,
            phone_number=user.phone_number,
            location=user.location,
            is_active=user.is_active,
        )
        orm_profile = FarmerProfile(
            user_id=user_id,
            primary_state=user.primary_state,
            primary_district=user.primary_district,
            preferred_units=user.preferred_units or "metric",
            experience_years=user.experience_years,
            bio=user.bio,
        )
        self._db.add(orm_user)
        self._db.add(orm_profile)
        self._db.commit()
        self._db.refresh(orm_user)
        return _orm_to_record(orm_user)

    def update(self, user: UserRecord) -> UserRecord:
        stmt = (
            select(User)
            .options(joinedload(User.profile))
            .where(User.id == user.id)
        )
        orm_user = self._db.execute(stmt).scalar_one_or_none()
        if orm_user is None:
            raise ValueError(f"User {user.id} not found for update.")

        orm_user.full_name = user.full_name
        orm_user.password_hash = user.password_hash
        orm_user.phone_number = user.phone_number
        orm_user.location = user.location
        orm_user.is_active = user.is_active
        orm_user.reset_token_hash = user.reset_token_hash
        orm_user.reset_token_expires_at = (
            datetime.fromisoformat(user.reset_token_expires_at)
            if user.reset_token_expires_at
            else None
        )

        if orm_user.profile is None:
            orm_user.profile = FarmerProfile(user_id=orm_user.id)
        orm_user.profile.primary_state = user.primary_state
        orm_user.profile.primary_district = user.primary_district
        orm_user.profile.preferred_units = user.preferred_units or "metric"
        orm_user.profile.experience_years = user.experience_years
        orm_user.profile.bio = user.bio

        self._db.commit()
        self._db.refresh(orm_user)
        return _orm_to_record(orm_user)


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    """Dependency provider yielding a PostgreSQL-backed user repository."""
    return SqlAlchemyUserRepository(db)
