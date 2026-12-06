from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.store import UserRecord
from app.db.session import get_db
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    InsightItem,
    PredictionHistoryItem,
)
from app.services import dashboard_service

router = APIRouter()


@router.get("/dashboard/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    """Return real dashboard KPIs and chart series derived from the user's database records."""
    return dashboard_service.get_dashboard_summary(db, current_user)


@router.get("/dashboard/insights", response_model=list[InsightItem])
def dashboard_insights(
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InsightItem]:
    """Return AI Agricultural Insights built strictly from persisted farm and model outputs."""
    return dashboard_service.get_ai_insights(db, current_user)


@router.get("/predictions/history", response_model=list[PredictionHistoryItem])
def prediction_history(
    module: Optional[str] = Query(default=None),
    current_user: UserRecord = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PredictionHistoryItem]:
    """Return unified prediction history across Crop, Risk, Harvest, and Leaf Disease modules."""
    return dashboard_service.get_prediction_history(db, current_user, module=module)
