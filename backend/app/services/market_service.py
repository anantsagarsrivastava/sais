from __future__ import annotations

import csv
import io
import logging
from datetime import date, datetime
from typing import Any, Optional
from fastapi import HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.integrations.agmarknet import (
    AgmarknetNotConfiguredError,
    fetch_agmarknet_prices,
)
from app.ml.market_forecaster import generate_price_forecast
from app.models.predictions import MarketPrice
from app.schemas.market import (
    MarketComparisonItem,
    MarketFiltersResponse,
    MarketForecastResponse,
    MarketIngestionResponse,
    MarketPriceItem,
    MarketPricesResponse,
    MarketSyncRequest,
)


def _normalize_col(name: str) -> str:
    return "".join(ch for ch in name.strip().lower() if ch.isalnum())


def _parse_date_flexible(raw: str) -> Optional[date]:
    text = (raw or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _parse_float(raw: Any) -> Optional[float]:
    if raw is None:
        return None
    text = str(raw).replace(",", "").strip()
    if not text:
        return None
    try:
        val = float(text)
        return val if val >= 0 else None
    except ValueError:
        return None


def get_market_filters(
    db: Session,
    crop: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
) -> MarketFiltersResponse:
    settings = get_settings()
    total = db.execute(select(func.count(MarketPrice.id))).scalar_one()

    crops = list(
        db.execute(select(MarketPrice.crop_name).distinct().order_by(MarketPrice.crop_name))
        .scalars()
        .all()
    )

    state_stmt = select(MarketPrice.state).distinct()
    if crop:
        state_stmt = state_stmt.where(MarketPrice.crop_name.ilike(crop))
    states = list(db.execute(state_stmt.order_by(MarketPrice.state)).scalars().all())

    dist_stmt = select(MarketPrice.district).distinct().where(MarketPrice.district.is_not(None))
    if crop:
        dist_stmt = dist_stmt.where(MarketPrice.crop_name.ilike(crop))
    if state:
        dist_stmt = dist_stmt.where(MarketPrice.state.ilike(state))
    districts = [d for d in db.execute(dist_stmt.order_by(MarketPrice.district)).scalars().all() if d]

    mkt_stmt = select(MarketPrice.market_name).distinct().where(MarketPrice.market_name.is_not(None))
    if crop:
        mkt_stmt = mkt_stmt.where(MarketPrice.crop_name.ilike(crop))
    if state:
        mkt_stmt = mkt_stmt.where(MarketPrice.state.ilike(state))
    if district:
        mkt_stmt = mkt_stmt.where(MarketPrice.district.ilike(district))
    markets = [m for m in db.execute(mkt_stmt.order_by(MarketPrice.market_name)).scalars().all() if m]

    return MarketFiltersResponse(
        crops=crops,
        states=states,
        districts=districts,
        markets=markets,
        total_records=int(total),
        agmarknet_configured=bool(settings.DATA_GOV_IN_API_KEY.strip()),
    )


def _apply_filters(
    stmt,
    crop: Optional[str],
    state: Optional[str],
    district: Optional[str],
    market: Optional[str],
):
    if crop:
        stmt = stmt.where(MarketPrice.crop_name.ilike(crop.strip()))
    if state:
        stmt = stmt.where(MarketPrice.state.ilike(state.strip()))
    if district:
        stmt = stmt.where(MarketPrice.district.ilike(district.strip()))
    if market:
        stmt = stmt.where(MarketPrice.market_name.ilike(market.strip()))
    return stmt


def get_market_prices(
    db: Session,
    *,
    crop: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    market: Optional[str] = None,
    limit: int = 200,
) -> MarketPricesResponse:
    stmt = select(MarketPrice)
    stmt = _apply_filters(stmt, crop, state, district, market)
    stmt = stmt.order_by(MarketPrice.price_date.asc()).limit(limit)
    rows = list(db.execute(stmt).scalars().all())

    items = [
        MarketPriceItem(
            id=r.id,
            crop_name=r.crop_name,
            state=r.state,
            district=r.district,
            market_name=r.market_name,
            price_date=r.price_date,
            min_price=float(r.min_price) if r.min_price is not None else None,
            max_price=float(r.max_price) if r.max_price is not None else None,
            modal_price=float(r.modal_price),
            unit=r.unit,
            data_source=r.data_source,
            created_at=r.created_at,
        )
        for r in rows
    ]

    if not items:
        return MarketPricesResponse(
            records=[],
            summary={
                "latest_modal_price": None,
                "avg_modal_price": None,
                "min_observed": None,
                "max_observed": None,
                "period_change_pct": None,
            },
        )

    modals = [i.modal_price for i in items]
    first_modal = modals[0]
    last_modal = modals[-1]
    change_pct = (
        round(((last_modal - first_modal) / first_modal) * 100.0, 2)
        if first_modal > 0 and len(modals) > 1
        else 0.0
    )
    mins = [i.min_price for i in items if i.min_price is not None]
    maxs = [i.max_price for i in items if i.max_price is not None]

    return MarketPricesResponse(
        records=items,
        summary={
            "latest_modal_price": round(last_modal, 2),
            "avg_modal_price": round(sum(modals) / len(modals), 2),
            "min_observed": round(min(mins) if mins else min(modals), 2),
            "max_observed": round(max(maxs) if maxs else max(modals), 2),
            "period_change_pct": change_pct,
        },
    )


def compare_markets(
    db: Session,
    *,
    crop: str,
    state: Optional[str] = None,
) -> list[MarketComparisonItem]:
    stmt = select(MarketPrice).where(MarketPrice.crop_name.ilike(crop.strip()))
    if state:
        stmt = stmt.where(MarketPrice.state.ilike(state.strip()))
    stmt = stmt.order_by(MarketPrice.price_date.asc())
    rows = list(db.execute(stmt).scalars().all())

    grouped: dict[tuple[str, str, str], list[MarketPrice]] = {}
    for r in rows:
        mkt = r.market_name or r.district or "General Market"
        key = (r.state, r.district or "", mkt)
        grouped.setdefault(key, []).append(r)

    comparisons: list[MarketComparisonItem] = []
    for (st, dist, mkt), group_rows in grouped.items():
        latest = group_rows[-1]
        modals = [float(x.modal_price) for x in group_rows]
        comparisons.append(
            MarketComparisonItem(
                market_name=mkt,
                district=dist or None,
                state=st,
                latest_date=latest.price_date,
                latest_modal_price=round(float(latest.modal_price), 2),
                avg_modal_price=round(sum(modals) / len(modals), 2),
                min_price=float(latest.min_price) if latest.min_price is not None else None,
                max_price=float(latest.max_price) if latest.max_price is not None else None,
                observations_count=len(group_rows),
            )
        )

    comparisons.sort(key=lambda c: c.latest_modal_price, reverse=True)
    return comparisons


def get_market_forecast(
    db: Session,
    *,
    crop: str,
    state: Optional[str] = None,
    district: Optional[str] = None,
    market: Optional[str] = None,
    horizon_days: int = 7,
) -> MarketForecastResponse:
    stmt = select(MarketPrice)
    stmt = _apply_filters(stmt, crop, state, district, market)
    stmt = stmt.order_by(MarketPrice.price_date.asc())
    rows = list(db.execute(stmt).scalars().all())

    observations = [(r.price_date, float(r.modal_price)) for r in rows]
    result = generate_price_forecast(observations, horizon_days=horizon_days)
    return MarketForecastResponse(**result)


def _persist_market_rows(
    db: Session,
    rows: list[dict[str, Any]],
    *,
    user_id: Optional[str],
) -> tuple[int, int]:
    inserted = 0
    skipped = 0
    for r in rows:
        exists_stmt = select(MarketPrice.id).where(
            MarketPrice.crop_name == r["crop_name"],
            MarketPrice.state == r["state"],
            MarketPrice.market_name == r["market_name"],
            MarketPrice.price_date == r["price_date"],
            MarketPrice.modal_price == r["modal_price"],
        )
        if db.execute(exists_stmt).scalar_one_or_none() is not None:
            skipped += 1
            continue

        db.add(
            MarketPrice(
                crop_name=r["crop_name"],
                state=r["state"],
                district=r["district"],
                market_name=r["market_name"],
                price_date=r["price_date"],
                min_price=r["min_price"],
                max_price=r["max_price"],
                modal_price=r["modal_price"],
                unit=r.get("unit", "INR/Quintal"),
                data_source=r["data_source"],
                uploaded_by_user_id=user_id,
            )
        )
        inserted += 1

    db.commit()
    return inserted, skipped


logger = logging.getLogger("sais.market")


def sync_agmarknet(
    db: Session, user_id: Optional[str], payload: MarketSyncRequest
) -> MarketIngestionResponse:
    try:
        rows = fetch_agmarknet_prices(
            commodity=payload.commodity,
            state=payload.state,
            district=payload.district,
            market=payload.market,
            limit=payload.limit,
        )
    except AgmarknetNotConfiguredError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Agmarknet API request failed: {exc}",
        ) from exc

    inserted, skipped = _persist_market_rows(db, rows, user_id=user_id)
    return MarketIngestionResponse(
        inserted_count=inserted,
        skipped_duplicates=skipped,
        invalid_rows=0,
        data_source="agmarknet_api",
        message=f"Synced {inserted} Agmarknet records ({skipped} duplicates skipped).",
    )


def background_sync_agmarknet_if_configured() -> None:
    """
    Runs at backend startup in a background thread when DATA_GOV_IN_API_KEY is set in .env
    and market_prices is empty, keeping market intelligence pre-populated server-side.
    """
    settings = get_settings()
    if not settings.DATA_GOV_IN_API_KEY.strip():
        return

    db = SessionLocal()
    try:
        count = db.execute(select(func.count(MarketPrice.id))).scalar_one()
        if count > 0:
            return
        rows = fetch_agmarknet_prices(limit=200)
        inserted, _ = _persist_market_rows(db, rows, user_id=None)
        logger.info("Background Agmarknet startup sync inserted %d records.", inserted)
    except Exception as exc:
        logger.warning("Background Agmarknet startup sync skipped: %s", exc)
    finally:
        db.close()


def ingest_market_csv(
    db: Session, user_id: str, file: UploadFile
) -> MarketIngestionResponse:
    raw_bytes = file.file.read()
    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw_bytes.decode("latin-1")

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded CSV file has no header row.",
        )

    col_map: dict[str, str] = {}
    for orig in reader.fieldnames:
        norm = _normalize_col(orig)
        if norm in ("cropname", "crop", "commodity"):
            col_map["crop"] = orig
        elif norm in ("state", "statename"):
            col_map["state"] = orig
        elif norm in ("district", "districtname"):
            col_map["district"] = orig
        elif norm in ("marketname", "market", "mandi"):
            col_map["market"] = orig
        elif norm in ("pricedate", "arrivaldate", "date"):
            col_map["date"] = orig
        elif norm in ("minprice", "min"):
            col_map["min"] = orig
        elif norm in ("maxprice", "max"):
            col_map["max"] = orig
        elif norm in ("modalprice", "modal", "price"):
            col_map["modal"] = orig
        elif norm in ("unit",):
            col_map["unit"] = orig

    required_keys = ("crop", "state", "date", "modal")
    missing_cols = [k for k in required_keys if k not in col_map]
    if missing_cols:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "CSV is missing required columns: crop_name/commodity, state, price_date/arrival_date, "
                "and modal_price."
            ),
        )

    valid_rows: list[dict[str, Any]] = []
    invalid_rows = 0

    for row in reader:
        crop_name = str(row.get(col_map["crop"], "")).strip()
        state_name = str(row.get(col_map["state"], "")).strip()
        parsed_date = _parse_date_flexible(str(row.get(col_map["date"], "")))
        modal_val = _parse_float(row.get(col_map["modal"]))

        if not crop_name or not state_name or parsed_date is None or modal_val is None:
            invalid_rows += 1
            continue

        valid_rows.append(
            {
                "crop_name": crop_name,
                "state": state_name,
                "district": str(row.get(col_map["district"], "")).strip() or None
                if "district" in col_map
                else None,
                "market_name": str(row.get(col_map["market"], "")).strip() or None
                if "market" in col_map
                else None,
                "price_date": parsed_date,
                "min_price": _parse_float(row.get(col_map["min"]))
                if "min" in col_map
                else None,
                "max_price": _parse_float(row.get(col_map["max"]))
                if "max" in col_map
                else None,
                "modal_price": modal_val,
                "unit": (
                    str(row.get(col_map["unit"], "")).strip() or "INR/Quintal"
                    if "unit" in col_map
                    else "INR/Quintal"
                ),
                "data_source": "csv_upload",
            }
        )

    if not valid_rows:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No valid market price rows found in uploaded CSV.",
        )

    inserted, skipped = _persist_market_rows(db, valid_rows, user_id=user_id)
    return MarketIngestionResponse(
        inserted_count=inserted,
        skipped_duplicates=skipped,
        invalid_rows=invalid_rows,
        data_source="csv_upload",
        message=f"Imported {inserted} records from CSV ({skipped} duplicates, {invalid_rows} skipped rows).",
    )
