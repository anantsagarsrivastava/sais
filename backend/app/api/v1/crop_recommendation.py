from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.crop_recommendation import (
    CropModelInfoResponse,
    CropPredictionRequest,
    CropPredictionResponse,
)
from app.services import crop_recommendation_service

router = APIRouter()


@router.post("/predict", response_model=CropPredictionResponse)
def predict_crop_endpoint(
    payload: CropPredictionRequest,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CropPredictionResponse:
    """Recommend optimal crop using trained ML model + SHAP explanation."""
    return crop_recommendation_service.run_crop_recommendation(
        db, current_user.id, payload
    )


@router.get("/model-info", response_model=CropModelInfoResponse)
def model_info_endpoint(
    _current_user: UserRecord = Depends(get_current_user),
) -> CropModelInfoResponse:
    """Return authentic model evaluation comparison, confusion matrix, and dataset limitations."""
    return crop_recommendation_service.get_crop_model_info()


@router.get("/history", response_model=list[CropPredictionResponse])
def recommendation_history_endpoint(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CropPredictionResponse]:
    """List saved crop recommendation runs for the current user."""
    return crop_recommendation_service.get_user_crop_history(db, current_user.id)
