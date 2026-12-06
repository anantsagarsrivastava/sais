from datetime import date
import io
from PIL import Image
import pytest
from fastapi import UploadFile
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import crop_recommendation as crop_router
from app.api.v1 import dashboard as dashboard_router
from app.api.v1 import farms as farms_router
from app.api.v1 import harvest as harvest_router
from app.api.v1 import leaf_disease as leaf_router
from app.api.v1 import weather_risk as weather_risk_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.models.farm import WeatherHistory
from app.models.predictions import MarketPrice
from app.schemas.auth import RegisterRequest
from app.schemas.crop_recommendation import CropPredictionRequest
from app.schemas.farm import FarmCreate
from app.schemas.harvest import HarvestPredictRequest
from app.schemas.weather_risk import RiskAnalyzeRequest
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
            full_name="Integrated Farmer",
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


def test_full_cross_module_ai_insights_integration(db: Session, tmp_path, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    get_settings.cache_clear()

    farmer = _create_user(db, "integrated@example.com")
    farm = farms_router.create_my_farm(
        FarmCreate(
            farm_name="Integrated Farm",
            location="Lucknow",
            state="Uttar Pradesh",
            district="Lucknow",
            farm_area_hectares=5.0,
            current_crop="Wheat",
            sowing_date=date(2026, 11, 15),
            soil_type="Clay",
            soil_ph=6.8,
            nitrogen=85.0,
            phosphorus=42.0,
            potassium=45.0,
            auto_fetch_weather=False,
        ),
        current_user=farmer,
        db=db,
    )

    db.add(
        WeatherHistory(
            farm_id=farm.id,
            temperature_c=23.0,
            humidity_pct=88.0,
            rainfall_mm=22.0,
            wind_speed_kmh=14.0,
            rain_probability_pct=80.0,
            source="open-meteo",
            raw_payload={
                "daily": {
                    "time": ["2026-12-05"],
                    "temperature_2m_max": [25.0],
                    "temperature_2m_min": [14.0],
                    "precipitation_sum": [32.0],
                    "precipitation_probability_max": [85],
                    "wind_speed_10m_max": [18.0],
                }
            },
        )
    )
    db.add(
        MarketPrice(
            crop_name="Wheat",
            state="Uttar Pradesh",
            district="Lucknow",
            market_name="Lucknow Mandi",
            price_date=date(2026, 12, 4),
            min_price=2280.0,
            max_price=2450.0,
            modal_price=2380.0,
            data_source="agmarknet_api",
        )
    )
    db.commit()

    # Run all 4 ML/DL prediction modules
    crop_router.predict_crop_endpoint(
        CropPredictionRequest(farm_id=farm.id, rainfall=120.0),
        current_user=farmer,
        db=db,
    )
    weather_risk_router.analyze_farm_weather_risk(
        RiskAnalyzeRequest(farm_id=farm.id, refresh_weather=False),
        current_user=farmer,
        db=db,
    )
    harvest_router.predict_harvest_endpoint(
        HarvestPredictRequest(farm_id=farm.id),
        current_user=farmer,
        db=db,
    )

    img = Image.new("RGB", (224, 224), color=(45, 130, 50))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    leaf_router.predict_leaf_disease_endpoint(
        file=UploadFile(filename="leaf.png", file=io.BytesIO(buf.getvalue())),
        farm_id=farm.id,
        current_user=farmer,
        db=db,
    )

    insights = dashboard_router.dashboard_insights(current_user=farmer, db=db)
    sources = {item.source_module for item in insights}
    assert "Weather & Risk" in sources
    assert "Crop Recommendation" in sources
    assert "Harvest Prediction" in sources
    assert "Market Intelligence" in sources
    assert "Leaf Disease Detection" in sources

    summary = dashboard_router.dashboard_summary(current_user=farmer, db=db)
    assert summary.total_farms == 1
    assert summary.weather_risk_level is not None
    assert summary.next_expected_harvest_date is not None
    assert len(summary.market_price_trends) == 1
    assert sum(h["count"] for h in summary.historical_predictions) == 4
    get_settings.cache_clear()
