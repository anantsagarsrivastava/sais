import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.auth.security import hash_password
from app.db.base import Base
from app.db.helpers import (
    get_or_create_farmer_profile,
    get_owned_farm_or_404,
    list_user_farms,
    upsert_soil_information,
)
import app.models  # noqa: F401
from app.models import Farm, User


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


def test_all_11_tables_registered():
    expected_tables = {
        "users",
        "farmer_profiles",
        "farms",
        "soil_information",
        "crop_history",
        "weather_history",
        "crop_recommendations",
        "risk_predictions",
        "market_prices",
        "harvest_predictions",
        "disease_predictions",
    }
    assert expected_tables.issubset(set(Base.metadata.tables.keys()))


def test_farm_ownership_isolation_and_soil_upsert(db: Session):
    user_a = User(
        full_name="Farmer A",
        email="farmer_a@example.com",
        password_hash=hash_password("Password123"),
        phone_number="9999999991",
        location="Lucknow, UP",
    )
    user_b = User(
        full_name="Farmer B",
        email="farmer_b@example.com",
        password_hash=hash_password("Password123"),
        phone_number="9999999992",
        location="Kanpur, UP",
    )
    db.add_all([user_a, user_b])
    db.flush()

    profile_a = get_or_create_farmer_profile(db, user_a.id)
    assert profile_a.user_id == user_a.id

    farm_a = Farm(
        user_id=user_a.id,
        farm_name="North Plot",
        location="Lucknow",
        state="Uttar Pradesh",
        district="Lucknow",
        farm_area_hectares=4.5,
        soil_type="Alluvial",
    )
    db.add(farm_a)
    db.commit()
    db.refresh(farm_a)

    # Owner can fetch and update soil
    owned = get_owned_farm_or_404(db, farm_a.id, user_a.id)
    assert owned.farm_name == "North Plot"

    soil = upsert_soil_information(
        db, owned, soil_ph=6.8, nitrogen=80.0, phosphorus=45.0, potassium=50.0
    )
    db.commit()
    assert float(soil.soil_ph) == 6.8

    # Another user is strictly blocked from accessing User A's farm
    with pytest.raises(HTTPException) as exc:
        get_owned_farm_or_404(db, farm_a.id, user_b.id)
    assert exc.value.status_code == 404

    assert len(list_user_farms(db, user_a.id)) == 1
    assert len(list_user_farms(db, user_b.id)) == 0
