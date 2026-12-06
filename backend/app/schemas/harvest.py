from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class HarvestPredictRequest(BaseModel):
    farm_id: Optional[str] = None
    crop_type: Optional[str] = Field(default=None, min_length=2, max_length=100)
    sowing_date: Optional[date] = None
    country_area: str = Field(default="India", max_length=100)
    avg_temp_c: Optional[float] = Field(default=None, ge=-10.0, le=55.0)
    annual_rainfall_mm: Optional[float] = Field(default=None, ge=0.0, le=6000.0)
    irrigation_availability: Optional[str] = Field(default=None, max_length=60)
    soil_ph: Optional[float] = Field(default=None, ge=0.0, le=14.0)


class InfluencingFactorItem(BaseModel):
    factor: str
    detail: str


class HarvestPredictionResponse(BaseModel):
    id: str
    farm_id: Optional[str] = None
    crop_name: str
    sowing_date: date
    estimated_harvest_date: date
    expected_duration_days: int
    predicted_yield: Optional[float] = None
    uncertainty_range: Optional[dict[str, Any]] = None
    influencing_factors: list[InfluencingFactorItem]
    yield_note: str
    model_name: str
    model_version: str
    created_at: datetime


class HarvestModelInfoResponse(BaseModel):
    generated_at: str
    dataset: dict[str, Any]
    model_comparisons: list[dict[str, Any]]
    selected_model: dict[str, Any]
    dataset_limitations: list[str]
