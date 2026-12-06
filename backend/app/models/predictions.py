from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, UUIDPrimaryKeyMixin, utc_now


class CropRecommendation(UUIDPrimaryKeyMixin, Base):
    """Persisted supervised ML crop recommendation output + SHAP explanation."""

    __tablename__ = "crop_recommendations"

    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_id: Mapped[Optional[str]] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    input_features: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    recommended_crop: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    alternatives: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    shap_explanation: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    model_version: Mapped[str] = mapped_column(String(80), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )


class RiskPrediction(UUIDPrimaryKeyMixin, Base):
    """Persisted weather and agricultural risk assessment."""

    __tablename__ = "risk_predictions"

    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    overall_risk_level: Mapped[str] = mapped_column(String(20), nullable=False)
    overall_risk_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    drought_risk: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    waterlogging_risk: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    heat_stress_risk: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    wind_damage_risk: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    fungal_condition_risk: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    recommendations: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    methodology_type: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )


class MarketPrice(UUIDPrimaryKeyMixin, Base):
    """Authentic agricultural mandi market price records (API or CSV upload)."""

    __tablename__ = "market_prices"
    __table_args__ = (
        Index("ix_market_crop_state_date", "crop_name", "state", "price_date"),
    )

    crop_name: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    state: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    district: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)
    market_name: Mapped[Optional[str]] = mapped_column(String(150), index=True, nullable=True)
    price_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    min_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    max_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    modal_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    unit: Mapped[str] = mapped_column(String(30), default="INR/Quintal", nullable=False)
    data_source: Mapped[str] = mapped_column(String(80), nullable=False)
    uploaded_by_user_id: Mapped[Optional[str]] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )


class HarvestPrediction(UUIDPrimaryKeyMixin, Base):
    """Persisted harvest window, duration, and yield/uncertainty estimate."""

    __tablename__ = "harvest_predictions"

    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_id: Mapped[Optional[str]] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    sowing_date: Mapped[date] = mapped_column(Date, nullable=False)
    estimated_harvest_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    predicted_yield: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2), nullable=True)
    uncertainty_range: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    influencing_factors: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    model_version: Mapped[str] = mapped_column(String(80), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )


class DiseasePrediction(UUIDPrimaryKeyMixin, Base):
    """Persisted PyTorch computer-vision leaf disease screening results."""

    __tablename__ = "disease_predictions"

    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_id: Mapped[Optional[str]] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    image_path: Mapped[str] = mapped_column(String(500), nullable=False)
    predicted_label: Mapped[str] = mapped_column(String(150), nullable=False)
    confidence: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    low_confidence_warning: Mapped[bool] = mapped_column(Boolean, nullable=False)
    top_predictions: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    advisory_snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    model_version: Mapped[str] = mapped_column(String(80), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )
