from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.leaf_disease import (
    DiseaseModelInfoResponse,
    DiseasePredictionResponse,
)
from app.services import leaf_disease_service

router = APIRouter()


@router.post("/predict", response_model=DiseasePredictionResponse)
def predict_leaf_disease_endpoint(
    file: UploadFile = File(...),
    farm_id: Optional[str] = Form(default=None),
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DiseasePredictionResponse:
    """Validate & preprocess uploaded leaf image, run PyTorch CNN, and save prediction."""
    return leaf_disease_service.run_leaf_disease_detection(
        db, current_user.id, file, farm_id=farm_id
    )


@router.get("/image/{prediction_id}")
def get_scan_image(
    prediction_id: str,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FileResponse:
    """Serve the user's own uploaded leaf scan image securely."""
    path = leaf_disease_service.get_owned_scan_image_path(
        db, prediction_id, current_user.id
    )
    return FileResponse(path)


@router.get("/knowledge-base")
def knowledge_base_endpoint(
    _current_user: UserRecord = Depends(get_current_user),
) -> dict:
    """Return curated plant disease information knowledge base."""
    return leaf_disease_service.get_knowledge_base()


@router.get("/model-info", response_model=DiseaseModelInfoResponse)
def leaf_model_info(
    _current_user: UserRecord = Depends(get_current_user),
) -> DiseaseModelInfoResponse:
    """Return PyTorch model metrics, training history, and PlantVillage limitations."""
    return leaf_disease_service.get_leaf_model_info()


@router.get("/history", response_model=list[DiseasePredictionResponse])
def leaf_scan_history(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DiseasePredictionResponse]:
    """List saved leaf disease scans for the authenticated user."""
    return leaf_disease_service.get_user_scan_history(db, current_user.id)
