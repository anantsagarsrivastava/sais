from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from sqlalchemy import (
    JSON,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utc_now


class Farm(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """User-owned farm parcel and agronomic metadata."""

    __tablename__ = "farms"

    user_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    farm_name: Mapped[str] = mapped_column(String(150), nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False)
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    farm_area_hectares: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    soil_type: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    irrigation_availability: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    current_crop: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    previous_crop: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    sowing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    growing_season: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    owner = relationship("User", back_populates="farms")
    soil_info: Mapped[Optional["SoilInformation"]] = relationship(
        back_populates="farm",
        uselist=False,
        cascade="all, delete-orphan",
    )
    crop_history: Mapped[list["CropHistory"]] = relationship(
        back_populates="farm",
        cascade="all, delete-orphan",
    )
    weather_history: Mapped[list["WeatherHistory"]] = relationship(
        back_populates="farm",
        cascade="all, delete-orphan",
    )


class SoilInformation(UUIDPrimaryKeyMixin, Base):
    """Latest soil nutrient & pH measurements for a farm."""

    __tablename__ = "soil_information"

    farm_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    soil_ph: Mapped[Optional[Decimal]] = mapped_column(Numeric(4, 2), nullable=True)
    nitrogen: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    phosphorus: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    potassium: Mapped[Optional[Decimal]] = mapped_column(Numeric(8, 2), nullable=True)
    organic_carbon: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2), nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    farm: Mapped["Farm"] = relationship(back_populates="soil_info")


class CropHistory(UUIDPrimaryKeyMixin, Base):
    """Historical planting and harvest yield records per farm."""

    __tablename__ = "crop_history"

    farm_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    season: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    sowing_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    harvest_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    actual_yield_kg_per_ha: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    farm: Mapped["Farm"] = relationship(back_populates="crop_history")


class WeatherHistory(UUIDPrimaryKeyMixin, Base):
    """Cached weather observations & forecasts linked to a farm."""

    __tablename__ = "weather_history"
    __table_args__ = (Index("ix_weather_farm_recorded", "farm_id", "recorded_at"),)

    farm_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("farms.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, index=True, nullable=False
    )
    temperature_c: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    humidity_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    rainfall_mm: Mapped[Decimal] = mapped_column(Numeric(7, 2), nullable=False)
    wind_speed_kmh: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    rain_probability_pct: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 2), nullable=True)
    source: Mapped[str] = mapped_column(String(50), default="open-meteo", nullable=False)
    raw_payload: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)

    farm: Mapped["Farm"] = relationship(back_populates="weather_history")
