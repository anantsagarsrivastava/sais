from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


class SoilInformationSchema(BaseModel):
    soil_ph: Optional[float] = Field(default=None, ge=0.0, le=14.0)
    nitrogen: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    phosphorus: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    potassium: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    organic_carbon: Optional[float] = Field(default=None, ge=0.0, le=100.0)


class SoilInformationResponse(SoilInformationSchema):
    id: str
    farm_id: str
    recorded_at: datetime


class CropHistoryCreate(BaseModel):
    crop_name: str = Field(..., min_length=2, max_length=100)
    season: Optional[str] = Field(default=None, max_length=50)
    sowing_date: Optional[date] = None
    harvest_date: Optional[date] = None
    actual_yield_kg_per_ha: Optional[float] = Field(default=None, ge=0.0, le=200000.0)
    notes: Optional[str] = Field(default=None, max_length=1000)


class CropHistoryResponse(CropHistoryCreate):
    id: str
    farm_id: str
    created_at: datetime


class WeatherSnapshotResponse(BaseModel):
    id: str
    farm_id: str
    recorded_at: datetime
    temperature_c: float
    humidity_pct: float
    rainfall_mm: float
    wind_speed_kmh: float
    rain_probability_pct: Optional[float] = None
    source: str
    daily_forecast: list[dict[str, Any]] = Field(default_factory=list)


class FarmCreate(BaseModel):
    farm_name: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=2, max_length=200)
    state: str = Field(..., min_length=2, max_length=100)
    district: str = Field(..., min_length=2, max_length=100)
    farm_area_hectares: float = Field(..., gt=0.0, le=100000.0)
    soil_type: Optional[str] = Field(default=None, max_length=80)
    irrigation_availability: Optional[str] = Field(default=None, max_length=60)
    current_crop: Optional[str] = Field(default=None, max_length=100)
    previous_crop: Optional[str] = Field(default=None, max_length=100)
    sowing_date: Optional[date] = None
    growing_season: Optional[str] = Field(default=None, max_length=50)
    soil_ph: Optional[float] = Field(default=None, ge=0.0, le=14.0)
    nitrogen: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    phosphorus: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    potassium: Optional[float] = Field(default=None, ge=0.0, le=1000.0)
    organic_carbon: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    auto_fetch_weather: bool = True

    @field_validator("farm_name", "location", "state", "district")
    @classmethod
    def clean_required_str(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned


class FarmUpdate(BaseModel):
    farm_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    location: Optional[str] = Field(default=None, min_length=2, max_length=200)
    state: Optional[str] = Field(default=None, min_length=2, max_length=100)
    district: Optional[str] = Field(default=None, min_length=2, max_length=100)
    farm_area_hectares: Optional[float] = Field(default=None, gt=0.0, le=100000.0)
    soil_type: Optional[str] = Field(default=None, max_length=80)
    irrigation_availability: Optional[str] = Field(default=None, max_length=60)
    current_crop: Optional[str] = Field(default=None, max_length=100)
    previous_crop: Optional[str] = Field(default=None, max_length=100)
    sowing_date: Optional[date] = None
    growing_season: Optional[str] = Field(default=None, max_length=50)


class FarmResponse(BaseModel):
    id: str
    user_id: str
    farm_name: str
    location: str
    state: str
    district: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    farm_area_hectares: float
    soil_type: Optional[str] = None
    irrigation_availability: Optional[str] = None
    current_crop: Optional[str] = None
    previous_crop: Optional[str] = None
    sowing_date: Optional[date] = None
    growing_season: Optional[str] = None
    soil_info: Optional[SoilInformationResponse] = None
    crop_history: list[CropHistoryResponse] = Field(default_factory=list)
    latest_weather: Optional[WeatherSnapshotResponse] = None
    created_at: datetime
    updated_at: datetime
