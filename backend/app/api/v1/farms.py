from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.farm import (
    CropHistoryCreate,
    CropHistoryResponse,
    FarmCreate,
    FarmResponse,
    FarmUpdate,
    SoilInformationResponse,
    SoilInformationSchema,
    WeatherSnapshotResponse,
)
from app.services import farm_service

router = APIRouter()


@router.get("", response_model=list[FarmResponse])
def list_my_farms(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FarmResponse]:
    """List all farms owned by the authenticated farmer."""
    return farm_service.get_farms(db, current_user.id)


@router.post("", response_model=FarmResponse, status_code=status.HTTP_201_CREATED)
def create_my_farm(
    payload: FarmCreate,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FarmResponse:
    """Create a new farm profile, optional initial soil data, and optional Open-Meteo sync."""
    return farm_service.create_farm(db, current_user.id, payload)


@router.get("/{farm_id}", response_model=FarmResponse)
def get_my_farm(
    farm_id: str,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FarmResponse:
    """Retrieve details for an owned farm."""
    return farm_service.get_farm_detail(db, farm_id, current_user.id)


@router.put("/{farm_id}", response_model=FarmResponse)
def update_my_farm(
    farm_id: str,
    payload: FarmUpdate,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FarmResponse:
    """Update metadata for an owned farm."""
    return farm_service.update_farm(db, farm_id, current_user.id, payload)


@router.delete("/{farm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_farm(
    farm_id: str,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Delete an owned farm and cascade its dependent records."""
    farm_service.delete_farm(db, farm_id, current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{farm_id}/soil", response_model=SoilInformationResponse)
def update_my_farm_soil(
    farm_id: str,
    payload: SoilInformationSchema,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SoilInformationResponse:
    """Create or update soil nutrient and pH measurements for an owned farm."""
    return farm_service.update_farm_soil(db, farm_id, current_user.id, payload)


@router.post(
    "/{farm_id}/crop-history",
    response_model=CropHistoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_my_farm_crop_history(
    farm_id: str,
    payload: CropHistoryCreate,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CropHistoryResponse:
    """Log a historical crop season and yield record for an owned farm."""
    return farm_service.add_crop_history(db, farm_id, current_user.id, payload)


@router.post("/{farm_id}/sync-weather", response_model=WeatherSnapshotResponse)
def sync_my_farm_weather(
    farm_id: str,
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeatherSnapshotResponse:
    """Retrieve live weather and 7-day forecast from Open-Meteo using farm location."""
    return farm_service.sync_farm_weather(db, farm_id, current_user.id)
