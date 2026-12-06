from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.harvest import (
    HarvestModelInfoResponse,
    HarvestPredictionResponse,
    HarvestPredictRequest,
)
from app.services import harvest_service

router = APIRouter()


@router.post("/predict", response_model=HarvestPredictionResponse)
def predict_harvest_endpoint(
    payload: HarvestPredictRequest,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HarvestPredictionResponse:
    """Predict harvest date, crop duration, and ML yield (where supported) + uncertainty."""
    return harvest_service.run_harvest_prediction(db, current_user.id, payload)


@router.get("/model-info", response_model=HarvestModelInfoResponse)
def harvest_model_info(
    _current_user: UserRecord = Depends(get_current_user),
) -> HarvestModelInfoResponse:
    """Return regression model evaluation metrics (MAE, RMSE, R^2) and dataset limitations."""
    return harvest_service.get_harvest_model_info()


@router.get("/history", response_model=list[HarvestPredictionResponse])
def harvest_history(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[HarvestPredictionResponse]:
    """List saved harvest predictions for the authenticated user."""
    return harvest_service.get_user_harvest_history(db, current_user.id)
