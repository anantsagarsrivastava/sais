from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class CropPredictionRequest(BaseModel):
    farm_id: Optional[str] = None
    nitrogen: Optional[float] = Field(default=None, ge=0.0, le=500.0)
    phosphorus: Optional[float] = Field(default=None, ge=0.0, le=500.0)
    potassium: Optional[float] = Field(default=None, ge=0.0, le=500.0)
    temperature: Optional[float] = Field(default=None, ge=-20.0, le=65.0)
    humidity: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    soil_ph: Optional[float] = Field(default=None, ge=0.0, le=14.0)
    rainfall: Optional[float] = Field(default=None, ge=0.0, le=5000.0)


class AlternativeCropItem(BaseModel):
    crop: str
    probability: float


class ShapFeatureItem(BaseModel):
    feature: str
    display_name: str
    value: float
    shap_value: float
    impact: str


class CropPredictionResponse(BaseModel):
    id: str
    farm_id: Optional[str] = None
    input_features: dict[str, float]
    recommended_crop: str
    confidence: float
    alternatives: list[AlternativeCropItem]
    shap_explanation: list[ShapFeatureItem]
    model_name: str
    model_version: str
    out_of_range_warnings: list[str]
    created_at: datetime


class CropModelInfoResponse(BaseModel):
    generated_at: str
    dataset: dict[str, Any]
    feature_engineering_experiment: dict[str, Any]
    model_comparisons: list[dict[str, Any]]
    selected_model: dict[str, Any]
    dataset_limitations: list[str]
