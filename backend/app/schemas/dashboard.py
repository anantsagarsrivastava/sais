from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel


class InsightItem(BaseModel):
    category: str
    severity: str  # info | warning | critical | positive
    title: str
    message: str
    source_module: str


class DashboardSummaryResponse(BaseModel):
    farmer_name: str
    total_farms: int
    total_farm_area_hectares: float
    primary_location: Optional[str] = None
    current_crop: Optional[str] = None
    weather_risk_level: Optional[str] = None
    next_expected_harvest_date: Optional[date] = None
    next_expected_harvest_crop: Optional[str] = None
    current_weather: Optional[dict[str, Any]] = None
    weather_trends: list[dict[str, Any]]
    crop_performance: list[dict[str, Any]]
    market_price_trends: list[dict[str, Any]]
    historical_predictions: list[dict[str, Any]]


class PredictionHistoryItem(BaseModel):
    id: str
    module: str
    farm_id: Optional[str] = None
    title: str
    summary: str
    confidence_or_score: Optional[float] = None
    created_at: datetime
