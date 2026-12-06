"""
Agmarknet / data.gov.in Agricultural Market Price API Client.

Configured strictly via server environment variable `DATA_GOV_IN_API_KEY` in `.env`.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional
import httpx

from app.core.config import get_settings

DATA_GOV_IN_BASE = "https://api.data.gov.in/resource"


class AgmarknetNotConfiguredError(RuntimeError):
    """Raised when DATA_GOV_IN_API_KEY is not set in server .env."""


def _parse_indian_date(raw: str) -> Optional[date]:
    text = (raw or "").strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def _to_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(str(val).replace(",", "").strip())
    except ValueError:
        return None


def fetch_agmarknet_prices(
    *,
    commodity: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    market: Optional[str] = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """
    Fetch authentic daily mandi price records from data.gov.in Agmarknet API.
    Uses extended read timeout (40s) with retry because data.gov.in frequently responds slowly.
    """
    settings = get_settings()
    api_key = settings.DATA_GOV_IN_API_KEY.strip()
    if not api_key:
        raise AgmarknetNotConfiguredError(
            "DATA_GOV_IN_API_KEY is not configured in server .env."
        )

    resource_id = settings.DATA_GOV_IN_AGMARKNET_RESOURCE_ID.strip()
    url = f"{DATA_GOV_IN_BASE}/{resource_id}"
    params: dict[str, Any] = {
        "api-key": api_key,
        "format": "json",
        "limit": min(max(limit, 1), 500),
    }
    if commodity:
        params["filters[commodity]"] = commodity.strip()
    if state:
        params["filters[state]"] = state.strip()
    if district:
        params["filters[district]"] = district.strip()
    if market:
        params["filters[market]"] = market.strip()

    timeout = httpx.Timeout(connect=10.0, read=40.0, write=10.0, pool=10.0)
    last_exc: Optional[Exception] = None
    payload: dict[str, Any] = {}

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
    }

    with httpx.Client(timeout=timeout, headers=headers) as client:
        for _attempt in range(2):
            try:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                payload = resp.json()
                last_exc = None
                break
            except httpx.TimeoutException as exc:
                last_exc = exc
                continue

    if last_exc is not None:
        raise last_exc

    normalized: list[dict[str, Any]] = []
    for row in payload.get("records") or []:
        parsed_date = _parse_indian_date(str(row.get("arrival_date", "")))
        modal = _to_float(row.get("modal_price"))
        crop_name = str(row.get("commodity", "")).strip()
        row_state = str(row.get("state", "")).strip()
        if not parsed_date or modal is None or not crop_name or not row_state:
            continue

        normalized.append(
            {
                "crop_name": crop_name,
                "state": row_state,
                "district": str(row.get("district", "")).strip() or None,
                "market_name": str(row.get("market", "")).strip() or None,
                "price_date": parsed_date,
                "min_price": _to_float(row.get("min_price")),
                "max_price": _to_float(row.get("max_price")),
                "modal_price": modal,
                "unit": "INR/Quintal",
                "data_source": "agmarknet_api",
            }
        )

    return normalized
