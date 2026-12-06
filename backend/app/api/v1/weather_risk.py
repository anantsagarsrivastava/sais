from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.weather_risk import (
    FarmWeatherForecastResponse,
    RiskAnalyzeRequest,
    RiskPredictionResponse,
)
from app.services import weather_risk_service

router = APIRouter()


@router.get("/farm/{farm_id}", response_model=FarmWeatherForecastResponse)
def get_farm_weather(
    farm_id: str,
    sync: bool = Query(default=True),
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FarmWeatherForecastResponse:
    """Retrieve live Open-Meteo current weather and 7-day forecast for an owned farm."""
    return weather_risk_service.get_farm_weather_and_forecast(
        db, farm_id, current_user.id, force_sync=sync
    )


@router.post("/analyze", response_model=RiskPredictionResponse)
def analyze_farm_weather_risk(
    payload: RiskAnalyzeRequest,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RiskPredictionResponse:
    """Run 5-dimension agricultural weather risk assessment and persist to PostgreSQL."""
    return weather_risk_service.analyze_farm_risk(db, current_user.id, payload)


@router.get("/history/{farm_id}", response_model=list[RiskPredictionResponse])
def get_risk_history(
    farm_id: str,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[RiskPredictionResponse]:
    """Retrieve saved risk assessments for an owned farm."""
    return weather_risk_service.get_farm_risk_history(db, farm_id, current_user.id)
