import io
import pytest
from fastapi import HTTPException, UploadFile
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1 import market as market_router
from app.auth.store import SqlAlchemyUserRepository, UserRecord
from app.db.base import Base
import app.models  # noqa: F401
from app.schemas.auth import RegisterRequest
from app.schemas.market import MarketSyncRequest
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
            full_name="Market Tester",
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


def test_market_csv_ingestion_filters_comparison_and_forecast(db: Session):
    farmer = _create_user(db, "market_tester@example.com")

    # Initial empty state returns 0 records (never fake prices)
    empty_filters = market_router.market_filters(
        crop=None, state=None, district=None, _current_user=farmer, db=db
    )
    assert empty_filters.total_records == 0

    # Upload 4 dates first -> forecast not available (< 7 distinct dates)
    csv_short = (
        "Commodity,State,District,Market,Arrival_Date,Min Price,Max Price,Modal Price\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,01/11/2026,2200,2400,2300\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,02/11/2026,2210,2420,2320\n"
        "Wheat,Uttar Pradesh,Kanpur,Kanpur Mandi,02/11/2026,2250,2450,2360\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,03/11/2026,2230,2440,2340\n"
    )
    up1 = UploadFile(filename="short.csv", file=io.BytesIO(csv_short.encode("utf-8")))
    ing1 = market_router.upload_market_csv(file=up1, current_user=farmer, db=db)
    assert ing1.inserted_count == 4

    fc_short = market_router.market_forecast(
        crop="Wheat",
        state=None,
        district=None,
        market=None,
        horizon_days=7,
        _current_user=farmer,
        db=db,
    )
    assert fc_short.forecast_available is False
    assert len(fc_short.historical) == 3

    # Upload 5 more distinct dates -> forecast becomes available (>= 7 dates)
    csv_more = (
        "crop_name,state,district,market_name,price_date,min_price,max_price,modal_price\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,2026-11-04,2240,2450,2350\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,2026-11-05,2260,2460,2370\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,2026-11-06,2270,2480,2380\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,2026-11-07,2280,2490,2395\n"
        "Wheat,Uttar Pradesh,Lucknow,Lucknow Mandi,2026-11-08,2290,2510,2410\n"
    )
    up2 = UploadFile(filename="more.csv", file=io.BytesIO(csv_more.encode("utf-8")))
    ing2 = market_router.upload_market_csv(file=up2, current_user=farmer, db=db)
    assert ing2.inserted_count == 5

    # Duplicate upload skips existing rows cleanly
    up_dup = UploadFile(filename="more.csv", file=io.BytesIO(csv_more.encode("utf-8")))
    ing_dup = market_router.upload_market_csv(file=up_dup, current_user=farmer, db=db)
    assert ing_dup.inserted_count == 0
    assert ing_dup.skipped_duplicates == 5

    prices = market_router.market_prices(
        crop="Wheat",
        state=None,
        district=None,
        market=None,
        _current_user=farmer,
        db=db,
    )
    assert len(prices.records) == 9
    assert prices.summary["latest_modal_price"] == 2410.0

    cmp_rows = market_router.compare_markets_endpoint(
        crop="Wheat", state=None, _current_user=farmer, db=db
    )
    assert len(cmp_rows) == 2

    fc_ready = market_router.market_forecast(
        crop="Wheat",
        state=None,
        district=None,
        market=None,
        horizon_days=7,
        _current_user=farmer,
        db=db,
    )
    assert fc_ready.forecast_available is True
    assert len(fc_ready.forecast) == 7
    assert all(pt.series_type == "historical" for pt in fc_ready.historical)
    assert all(pt.series_type == "forecast" for pt in fc_ready.forecast)


def test_agmarknet_sync_uses_server_env_only(db: Session, monkeypatch):
    from datetime import date
    from app.core.config import get_settings
    from app.services import market_service

    monkeypatch.setenv("DATA_GOV_IN_API_KEY", "")
    get_settings.cache_clear()

    farmer = _create_user(db, "agmarknet_test@example.com")
    with pytest.raises(HTTPException) as exc:
        market_router.sync_agmarknet_endpoint(
            MarketSyncRequest(commodity="Wheat"),
            current_user=farmer,
            db=db,
        )
    assert exc.value.status_code == 400
    assert "DATA_GOV_IN_API_KEY" in exc.value.detail
    get_settings.cache_clear()

    monkeypatch.setattr(
        market_service,
        "fetch_agmarknet_prices",
        lambda **kwargs: [
            {
                "crop_name": "Wheat",
                "state": "Uttar Pradesh",
                "district": "Lucknow",
                "market_name": "Lucknow Mandi",
                "price_date": date(2026, 12, 1),
                "min_price": 2300.0,
                "max_price": 2500.0,
                "modal_price": 2400.0,
                "unit": "INR/Quintal",
                "data_source": "agmarknet_api",
            }
        ],
    )
    res = market_router.sync_agmarknet_endpoint(
        MarketSyncRequest(commodity="Wheat"),
        current_user=farmer,
        db=db,
    )
    assert res.inserted_count == 1
    assert res.data_source == "agmarknet_api"
