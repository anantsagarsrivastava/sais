import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import crop_recommendation as crop_router
from app.api.v1 import dashboard as dashboard_router
from app.api.v1 import farms as farms_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.schemas.auth import RegisterRequest
from app.schemas.crop_recommendation import CropPredictionRequest
from app.schemas.farm import FarmCreate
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
            full_name="ML Tester",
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


def test_crop_model_info_and_manual_prediction_with_shap(db: Session):
    farmer = _create_user(db, "crop_manual@example.com")

    info = crop_router.model_info_endpoint(_current_user=farmer)
    assert info.dataset["total_rows"] == 2200
    assert info.dataset["num_classes"] == 22
    assert len(info.model_comparisons) == 3

    # Rice-like soil & climate conditions
    pred = crop_router.predict_crop_endpoint(
        CropPredictionRequest(
            nitrogen=90,
            phosphorus=42,
            potassium=43,
            temperature=21.5,
            humidity=82.0,
            soil_ph=6.5,
            rainfall=210.0,
        ),
        current_user=farmer,
        db=db,
    )
    assert pred.recommended_crop
    assert 0.0 <= pred.confidence <= 1.0
    assert len(pred.alternatives) == 5
    assert len(pred.shap_explanation) == 7

    # Out-of-range input produces transparent warning
    extreme = crop_router.predict_crop_endpoint(
        CropPredictionRequest(
            nitrogen=350,
            phosphorus=42,
            potassium=43,
            temperature=21.5,
            humidity=82.0,
            soil_ph=6.5,
            rainfall=210.0,
        ),
        current_user=farmer,
        db=db,
    )
    assert len(extreme.out_of_range_warnings) >= 1

    # Saved to history and visible in unified prediction history
    hist = crop_router.recommendation_history_endpoint(current_user=farmer, db=db)
    assert len(hist) == 2
    unified = dashboard_router.prediction_history(module="crop", current_user=farmer, db=db)
    assert len(unified) == 2


def test_crop_prediction_using_farm_soil_and_ownership_guard(db: Session):
    owner = _create_user(db, "crop_owner@example.com")
    intruder = _create_user(db, "crop_intruder@example.com")

    farm = farms_router.create_my_farm(
        FarmCreate(
            farm_name="Paddy Plot",
            location="Lucknow",
            state="Uttar Pradesh",
            district="Lucknow",
            farm_area_hectares=3.0,
            soil_ph=6.5,
            nitrogen=85.0,
            phosphorus=45.0,
            potassium=40.0,
            auto_fetch_weather=False,
        ),
        current_user=owner,
        db=db,
    )

    # Owner can predict using farm soil + weather overrides
    pred = crop_router.predict_crop_endpoint(
        CropPredictionRequest(
            farm_id=farm.id,
            temperature=23.0,
            humidity=80.0,
            rainfall=195.0,
        ),
        current_user=owner,
        db=db,
    )
    assert pred.farm_id == farm.id
    assert pred.input_features["N"] == 85.0

    # Intruder cannot use owner's farm_id
    with pytest.raises(HTTPException) as exc:
        crop_router.predict_crop_endpoint(
            CropPredictionRequest(
                farm_id=farm.id,
                temperature=23.0,
                humidity=80.0,
                rainfall=195.0,
            ),
            current_user=intruder,
            db=db,
        )
    assert exc.value.status_code == 404
