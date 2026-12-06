from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class RiskAnalyzeRequest(BaseModel):
    farm_id: str
    refresh_weather: bool = True


class RiskFactorDetail(BaseModel):
    name: str
    score: float
    level: str
    rationale: str


class RiskPredictionResponse(BaseModel):
    id: str
    farm_id: str
    farm_name: str
    overall_risk_level: str
    overall_risk_score: float
    drought_risk: RiskFactorDetail
    waterlogging_risk: RiskFactorDetail
    heat_stress_risk: RiskFactorDetail
    wind_damage_risk: RiskFactorDetail
    fungal_condition_risk: RiskFactorDetail
    recommendations: list[str]
    methodology_type: str
    methodology_notice: str
    weather_snapshot: dict[str, Any]
    created_at: datetime


class FarmWeatherForecastResponse(BaseModel):
    farm_id: str
    farm_name: str
    location: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    temperature_c: float
    humidity_pct: float
    rainfall_mm: float
    wind_speed_kmh: float
    rain_probability_pct: Optional[float] = None
    source: str
    recorded_at: datetime
    daily_forecast: list[dict[str, Any]]
