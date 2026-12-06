from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.farm import Farm, SoilInformation, WeatherHistory
from app.models.user import FarmerProfile


def get_owned_farm_or_404(db: Session, farm_id: str, user_id: str) -> Farm:
    """
    Fetch a farm by ID while strictly enforcing ownership (`farm.user_id == user_id`).
    Returns 404 whether the farm does not exist or belongs to another user so private IDs are never leaked.
    """
    stmt = (
        select(Farm)
        .options(joinedload(Farm.soil_info), joinedload(Farm.crop_history))
        .where(Farm.id == farm_id, Farm.user_id == user_id)
    )
    farm = db.execute(stmt).unique().scalar_one_or_none()
    if farm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farm not found.",
        )
    return farm


def list_user_farms(db: Session, user_id: str) -> list[Farm]:
    """Return all farms owned by the authenticated user, ordered by newest first."""
    stmt = (
        select(Farm)
        .options(joinedload(Farm.soil_info))
        .where(Farm.user_id == user_id)
        .order_by(Farm.created_at.desc())
    )
    return list(db.execute(stmt).unique().scalars().all())


def get_or_create_farmer_profile(db: Session, user_id: str) -> FarmerProfile:
    """Retrieve or lazily initialize the 1:1 FarmerProfile record for a user."""
    stmt = select(FarmerProfile).where(FarmerProfile.user_id == user_id)
    profile = db.execute(stmt).scalar_one_or_none()
    if profile is None:
        profile = FarmerProfile(user_id=user_id, preferred_units="metric")
        db.add(profile)
        db.flush()
    return profile


def upsert_soil_information(
    db: Session,
    farm: Farm,
    *,
    soil_ph: Optional[float] = None,
    nitrogen: Optional[float] = None,
    phosphorus: Optional[float] = None,
    potassium: Optional[float] = None,
    organic_carbon: Optional[float] = None,
) -> SoilInformation:
    """Create or update the latest SoilInformation record for an owned farm."""
    soil = farm.soil_info
    if soil is None:
        soil = SoilInformation(farm_id=farm.id)
        db.add(soil)

    if soil_ph is not None:
        soil.soil_ph = soil_ph  # type: ignore[assignment]
    if nitrogen is not None:
        soil.nitrogen = nitrogen  # type: ignore[assignment]
    if phosphorus is not None:
        soil.phosphorus = phosphorus  # type: ignore[assignment]
    if potassium is not None:
        soil.potassium = potassium  # type: ignore[assignment]
    if organic_carbon is not None:
        soil.organic_carbon = organic_carbon  # type: ignore[assignment]

    db.flush()
    return soil


def get_latest_farm_weather(db: Session, farm_id: str) -> Optional[WeatherHistory]:
    """Return the most recent cached weather observation for a farm."""
    stmt = (
        select(WeatherHistory)
        .where(WeatherHistory.farm_id == farm_id)
        .order_by(WeatherHistory.recorded_at.desc())
        .limit(1)
    )
    return db.execute(stmt).scalar_one_or_none()
