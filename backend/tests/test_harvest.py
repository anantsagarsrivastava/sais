from datetime import date
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import dashboard as dashboard_router
from app.api.v1 import farms as farms_router
from app.api.v1 import harvest as harvest_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.schemas.auth import RegisterRequest
from app.schemas.farm import FarmCreate
from app.schemas.harvest import HarvestPredictRequest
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


def _create_user(db: Session, email: str) -> UserRecord:
    repo = SqlAlchemyUserRepository(db)
    res = auth_service.register_user(
        RegisterRequest(
            full_name="Harvest Tester",
            email=email,
            password="Password123",
            confirm_password="Password123",
            phone_number="+91 9876543210",
            location="Lucknow, UP",
        ),
        repo=repo,
    )
    user = repo.get_by_id(res.user.id)
    assert user is not None
    return user


def test_harvest_model_info_and_supported_vs_unsupported_crops(db: Session):
    farmer = _create_user(db, "harvest_tester@example.com")

    info = harvest_router.harvest_model_info(_current_user=farmer)
    assert info.dataset["total_rows"] == 28242
    assert len(info.model_comparisons) == 3

    # Supported FAO crop ("Wheat") yields numeric regression prediction + uncertainty
    wheat_res = harvest_router.predict_harvest_endpoint(
        HarvestPredictRequest(
            crop_type="Wheat",
            sowing_date=date(2026, 11, 15),
            country_area="India",
            avg_temp_c=22.0,
            annual_rainfall_mm=1050.0,
            irrigation_availability="Canal",
        ),
        current_user=farmer,
        db=db,
    )
    assert wheat_res.crop_name == "Wheat"
    assert wheat_res.expected_duration_days >= 110
    assert wheat_res.predicted_yield is not None and wheat_res.predicted_yield > 0
    assert wheat_res.uncertainty_range is not None
    assert wheat_res.uncertainty_range["rmse_margin"] is not None

    # Unsupported crop ("Tomato") does NOT fabricate yield; provides harvest window honestly
    tomato_res = harvest_router.predict_harvest_endpoint(
        HarvestPredictRequest(
            crop_type="Tomato",
            sowing_date=date(2026, 11, 1),
            country_area="India",
        ),
        current_user=farmer,
        db=db,
    )
    assert tomato_res.predicted_yield is None
    assert "outside" in tomato_res.yield_note.lower()

    # Dashboard Next Expected Harvest KPI updates from latest saved prediction
    summary = dashboard_router.dashboard_summary(current_user=farmer, db=db)
    assert summary.next_expected_harvest_date == tomato_res.estimated_harvest_date


def test_harvest_prediction_farm_link_and_ownership_guard(db: Session):
    owner = _create_user(db, "harvest_owner@example.com")
    other = _create_user(db, "harvest_other@example.com")

    farm = farms_router.create_my_farm(
        FarmCreate(
            farm_name="Maize Plot",
            location="Lucknow",
            state="Uttar Pradesh",
            district="Lucknow",
            farm_area_hectares=3.0,
            current_crop="Maize",
            sowing_date=date(2026, 7, 1),
            irrigation_availability="Drip",
            auto_fetch_weather=False,
        ),
        current_user=owner,
        db=db,
    )

    res = harvest_router.predict_harvest_endpoint(
        HarvestPredictRequest(farm_id=farm.id),
        current_user=owner,
        db=db,
    )
    assert res.farm_id == farm.id
    assert res.crop_name == "Maize"
    assert res.predicted_yield is not None

    with pytest.raises(HTTPException) as exc:
        harvest_router.predict_harvest_endpoint(
            HarvestPredictRequest(farm_id=farm.id),
            current_user=other,
            db=db,
        )
    assert exc.value.status_code == 404
