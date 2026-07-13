"""Supplier risk domain entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.domain.value_objects.risk_score import RiskScore


@dataclass
class SupplierRisk:
    """Snapshot of a calculated supplier risk for a country."""

    country_iso: str
    country_iso3: str
    country_name: str
    score: RiskScore
    consulted_at: datetime
    updated_at: datetime | None = None
    region: str | None = None
    subregion: str | None = None
    capital: str | None = None
    landlocked: bool = False
    borders: list[str] = field(default_factory=list)
    currencies: list[str] = field(default_factory=list)
    political_stability: float | None = None
    political_stability_year: str | None = None
    fx_volatility_pct: float | None = None
    notes: str | None = None
    breakdown: dict[str, Any] = field(default_factory=dict)
    raw_country_json: dict[str, Any] = field(default_factory=dict)
    id: int | None = None
