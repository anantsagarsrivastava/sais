from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class MarketFiltersResponse(BaseModel):
    crops: list[str]
    states: list[str]
    districts: list[str]
    markets: list[str]
    total_records: int
    agmarknet_configured: bool


class MarketPriceItem(BaseModel):
    id: str
    crop_name: str
    state: str
    district: Optional[str] = None
    market_name: Optional[str] = None
    price_date: date
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    modal_price: float
    unit: str
    data_source: str
    created_at: datetime


class MarketPricesResponse(BaseModel):
    records: list[MarketPriceItem]
    summary: dict[str, Optional[float]]


class MarketComparisonItem(BaseModel):
    market_name: str
    district: Optional[str] = None
    state: str
    latest_date: date
    latest_modal_price: float
    avg_modal_price: float
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    observations_count: int


class MarketForecastPoint(BaseModel):
    date: str
    modal_price: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    series_type: str  # "historical" | "forecast"


class MarketForecastResponse(BaseModel):
    forecast_available: bool
    reason: Optional[str] = None
    historical: list[MarketForecastPoint]
    forecast: list[MarketForecastPoint]
    model_note: Optional[str] = None


class MarketSyncRequest(BaseModel):
    commodity: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    market: Optional[str] = None
    limit: int = 100


class MarketIngestionResponse(BaseModel):
    inserted_count: int
    skipped_duplicates: int
    invalid_rows: int
    data_source: str
    message: str
