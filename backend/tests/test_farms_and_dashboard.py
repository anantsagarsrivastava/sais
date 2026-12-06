from datetime import date
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import dashboard as dashboard_router
from app.api.v1 import farms as farms_router
from app.auth.security import hash_password
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.schemas.auth import RegisterRequest
from app.schemas.farm import (
    CropHistoryCreate,
    FarmCreate,
    FarmUpdate,
    SoilInformationSchema,
)
from app.services import auth_service


@pytest.fixture
def db() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)

    @event.listens_for(engine, "connect")
    def enable_fk(dbapi_conn, _conn_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _create_user(db: Session, email: str, name: str) -> UserRecord:
    repo = SqlAlchemyUserRepository(db)
    token_res = auth_service.register_user(
        RegisterRequest(
            full_name=name,
            email=email,
            password="Password123",
            confirm_password="Password123",
            phone_number="+91 9876543210",
            location="Lucknow, UP",
        ),
        repo=repo,
    )
    user = repo.get_by_id(token_res.user.id)
    assert user is not None
    return user


def test_farm_crud_soil_history_and_dashboard_summary(db: Session):
    farmer = _create_user(db, "owner@example.com", "Anant Sagar")
    other_farmer = _create_user(db, "other@example.com", "Other Farmer")

    # Empty dashboard starts cleanly with zero fake metrics
    empty_summary = dashboard_router.dashboard_summary(current_user=farmer, db=db)
    assert empty_summary.total_farms == 0
    assert empty_summary.total_farm_area_hectares == 0.0
    assert empty_summary.current_crop is None
    assert empty_summary.weather_risk_level is None

    # Create farm (disable external Open-Meteo call during offline unit test)
    created = farms_router.create_my_farm(
        FarmCreate(
            farm_name="Lucknow North Plot",
            location="Lucknow",
            state="Uttar Pradesh",
            district="Lucknow",
            farm_area_hectares=3.5,
            soil_type="Alluvial",
            irrigation_availability="Canal",
            current_crop="Wheat",
            previous_crop="Rice",
            sowing_date=date(2026, 11, 15),
            growing_season="Rabi",
            soil_ph=6.7,
            nitrogen=85.0,
            phosphorus=42.0,
            potassium=48.0,
            auto_fetch_weather=False,
        ),
        current_user=farmer,
        db=db,
    )
    assert created.farm_name == "Lucknow North Plot"
    assert created.soil_info is not None
    assert created.soil_info.soil_ph == 6.7

    # Update farm & soil
    updated = farms_router.update_my_farm(
        created.id,
        FarmUpdate(farm_area_hectares=4.2),
        current_user=farmer,
        db=db,
    )
    assert updated.farm_area_hectares == 4.2

    soil = farms_router.update_my_farm_soil(
        created.id,
        SoilInformationSchema(soil_ph=5.2, nitrogen=90.0),
        current_user=farmer,
        db=db,
    )
    assert soil.soil_ph == 5.2

    # Log crop history
    hist = farms_router.add_my_farm_crop_history(
        created.id,
        CropHistoryCreate(crop_name="Rice", season="Kharif 2026", actual_yield_kg_per_ha=4100.0),
        current_user=farmer,
        db=db,
    )
    assert hist.crop_name == "Rice"

    # Dashboard reflects real saved records & generates acidic soil insight
    summary = dashboard_router.dashboard_summary(current_user=farmer, db=db)
    assert summary.total_farms == 1
    assert summary.total_farm_area_hectares == 4.2
    assert summary.current_crop == "Wheat"
    assert len(summary.crop_performance) == 1

    insights = dashboard_router.dashboard_insights(current_user=farmer, db=db)
    assert any("Acidic soil pH" in item.title for item in insights)

    # Other user cannot read, edit, or delete farmer's farm
    with pytest.raises(HTTPException) as exc_get:
        farms_router.get_my_farm(created.id, current_user=other_farmer, db=db)
    assert exc_get.value.status_code == 404

    with pytest.raises(HTTPException) as exc_del:
        farms_router.delete_my_farm(created.id, current_user=other_farmer, db=db)
    assert exc_del.value.status_code == 404

    # Owner can delete farm cleanly
    farms_router.delete_my_farm(created.id, current_user=farmer, db=db)
    assert farms_router.list_my_farms(current_user=farmer, db=db) == []


def test_open_meteo_settings_present():
    from app.core.config import get_settings

    settings = get_settings()
    assert settings.OPEN_METEO_BASE_URL.startswith("https://")
    assert settings.OPEN_METEO_GEOCODING_URL.startswith("https://")
