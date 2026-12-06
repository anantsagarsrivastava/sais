from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class TopDiseasePrediction(BaseModel):
    label: str
    display_name: str
    confidence: float


class DiseasePredictionResponse(BaseModel):
    id: str
    farm_id: Optional[str] = None
    image_url: str
    predicted_label: str
    display_name: str
    confidence: float
    low_confidence_warning: bool
    top_predictions: list[TopDiseasePrediction]
    advisory: dict[str, Any]
    model_version: str
    created_at: datetime


class DiseaseModelInfoResponse(BaseModel):
    generated_at: str
    architecture: str
    model_version: str
    dataset: dict[str, Any]
    metrics: dict[str, Any]
    epoch_history: list[dict[str, Any]]
    dataset_limitations: list[str]
