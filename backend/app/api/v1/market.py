from typing import Optional
from fastapi import APIRouter, Depends, File, Query, Response, UploadFile
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.market import (
    MarketComparisonItem,
    MarketFiltersResponse,
    MarketForecastResponse,
    MarketIngestionResponse,
    MarketPricesResponse,
    MarketSyncRequest,
)
from app.services import market_service

router = APIRouter()


@router.get("/filters", response_model=MarketFiltersResponse)
def market_filters(
    crop: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    district: Optional[str] = Query(default=None),
    _current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketFiltersResponse:
    """Return available crop, state, district, and market filter options from stored data."""
    return market_service.get_market_filters(db, crop=crop, state=state, district=district)


@router.get("/prices", response_model=MarketPricesResponse)
def market_prices(
    crop: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    district: Optional[str] = Query(default=None),
    market: Optional[str] = Query(default=None),
    _current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketPricesResponse:
    """Retrieve historical min, max, and modal market prices with summary statistics."""
    return market_service.get_market_prices(
        db, crop=crop, state=state, district=district, market=market
    )


@router.get("/compare", response_model=list[MarketComparisonItem])
def compare_markets_endpoint(
    crop: str = Query(...),
    state: Optional[str] = Query(default=None),
    _current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MarketComparisonItem]:
    """Compare latest and average prices across markets for a selected crop."""
    return market_service.compare_markets(db, crop=crop, state=state)


@router.get("/forecast", response_model=MarketForecastResponse)
def market_forecast(
    crop: str = Query(...),
    state: Optional[str] = Query(default=None),
    district: Optional[str] = Query(default=None),
    market: Optional[str] = Query(default=None),
    horizon_days: int = Query(default=7, ge=3, le=14),
    _current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketForecastResponse:
    """Generate time-series forecast when sufficient historical dates exist."""
    return market_service.get_market_forecast(
        db,
        crop=crop,
        state=state,
        district=district,
        market=market,
        horizon_days=horizon_days,
    )


@router.post("/sync-agmarknet", response_model=MarketIngestionResponse)
def sync_agmarknet_endpoint(
    payload: MarketSyncRequest,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketIngestionResponse:
    """Pull authentic mandi prices from data.gov.in Agmarknet API when configured."""
    return market_service.sync_agmarknet(db, current_user.id, payload)


@router.post("/upload-csv", response_model=MarketIngestionResponse)
def upload_market_csv(
    file: UploadFile = File(...),
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MarketIngestionResponse:
    """Upload authentic market price CSV data (Agmarknet export or custom mandi sheet)."""
    return market_service.ingest_market_csv(db, current_user.id, file)


@router.get("/csv-template")
def download_csv_template() -> Response:
    """Download an empty CSV template showing supported column headers (no fake prices)."""
    headers_csv = "crop_name,state,district,market_name,price_date,min_price,max_price,modal_price,unit\n"
    return Response(
        content=headers_csv,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sais_market_prices_template.csv"},
    )
