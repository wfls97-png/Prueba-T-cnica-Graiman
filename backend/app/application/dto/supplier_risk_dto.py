"""Application DTOs for supplier risk."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class SupplierRiskDTO:
    country_iso: str
    country_iso3: str
    country_name: str
    score_total: float
    score_level: str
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


@dataclass
class CompareSupplierRiskDTO:
    countries: list[SupplierRiskDTO] = field(default_factory=list)


@dataclass
class HistoryItemDTO:
    country_iso: str
    country_name: str
    score_total: float
    score_level: str
    consulted_at: datetime
    updated_at: datetime | None = None
