import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import dashboard as dashboard_router
from app.api.v1 import farms as farms_router
from app.api.v1 import weather_risk as weather_risk_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.ml.risk_analyzer import analyze_agricultural_risks
from app.models.farm import WeatherHistory
from app.schemas.auth import RegisterRequest
from app.schemas.farm import FarmCreate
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
            full_name="Risk Tester",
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


def test_risk_analyzer_dimensions_and_thresholds():
    hot_dry = analyze_agricultural_risks(
        temperature_c=42.5,
        humidity_pct=25.0,
        rainfall_mm=0.0,
        wind_speed_kmh=12.0,
        daily_forecast=[
            {"date": "2026-05-01", "temp_max_c": 43.0, "rainfall_mm": 0.0, "wind_speed_max_kmh": 14.0}
        ],
        irrigation_availability="Rainfed",
        soil_type="Sandy",
    )
    assert hot_dry["methodology_type"] == "rule_based_prototype"
    assert hot_dry["heat_stress_risk"]["level"] == "High"
    assert hot_dry["drought_risk"]["level"] == "High"

    wet_humid = analyze_agricultural_risks(
        temperature_c=24.0,
        humidity_pct=90.0,
        rainfall_mm=30.0,
        wind_speed_kmh=48.0,
        daily_forecast=[
            {"date": "2026-08-01", "temp_max_c": 26.0, "rainfall_mm": 62.0, "wind_speed_max_kmh": 56.0}
        ],
        irrigation_availability="Canal",
        soil_type="Black Clay",
    )
    assert wet_humid["waterlogging_risk"]["level"] == "High"
    assert wet_humid["wind_damage_risk"]["level"] == "High"
    assert wet_humid["fungal_condition_risk"]["level"] == "High"


def test_weather_risk_persistence_and_ownership_guard(db: Session):
    owner = _create_user(db, "risk_owner@example.com")
    other = _create_user(db, "risk_other@example.com")

    farm = farms_router.create_my_farm(
        FarmCreate(
            farm_name="River Basin Farm",
            location="Lucknow",
            state="Uttar Pradesh",
            district="Lucknow",
            farm_area_hectares=4.0,
            soil_type="Clay",
            auto_fetch_weather=False,
        ),
        current_user=owner,
        db=db,
    )

    # Seed a cached Open-Meteo snapshot so test runs offline deterministically
    db.add(
        WeatherHistory(
            farm_id=farm.id,
            temperature_c=25.0,
            humidity_pct=88.0,
            rainfall_mm=18.0,
            wind_speed_kmh=15.0,
            rain_probability_pct=75.0,
            source="open-meteo",
            raw_payload={
                "daily": {
                    "time": ["2026-08-01"],
                    "temperature_2m_max": [27.0],
                    "temperature_2m_min": [21.0],
                    "precipitation_sum": [35.0],
                    "precipitation_probability_max": [80],
                    "wind_speed_10m_max": [20.0],
                }
            },
        )
    )
    db.commit()

    res = weather_risk_router.analyze_farm_weather_risk(
        RiskAnalyzeRequest(farm_id=farm.id, refresh_weather=False),
        current_user=owner,
        db=db,
    )
    assert res.overall_risk_level in ("Low", "Medium", "High")
    assert res.methodology_type == "rule_based_prototype"

    # Dashboard Weather Risk KPI reflects persisted assessment
    summary = dashboard_router.dashboard_summary(current_user=owner, db=db)
    assert summary.weather_risk_level == res.overall_risk_level

    # Intruder cannot analyze or read owner's farm risk history
    with pytest.raises(HTTPException) as exc:
        weather_risk_router.analyze_farm_weather_risk(
            RiskAnalyzeRequest(farm_id=farm.id, refresh_weather=False),
            current_user=other,
            db=db,
        )
    assert exc.value.status_code == 404
