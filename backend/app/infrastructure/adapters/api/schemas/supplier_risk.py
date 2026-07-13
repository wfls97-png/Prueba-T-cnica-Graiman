"""Pydantic request/response schemas for the HTTP API."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class SupplierRiskResponse(BaseModel):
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
    borders: list[str] = Field(default_factory=list)
    currencies: list[str] = Field(default_factory=list)
    political_stability: float | None = None
    political_stability_year: str | None = None
    fx_volatility_pct: float | None = None
    notes: str | None = None
    breakdown: dict[str, Any] = Field(default_factory=dict)


class CompareSupplierRiskResponse(BaseModel):
    countries: list[SupplierRiskResponse] = Field(default_factory=list)


class HistoryItemResponse(BaseModel):
    country_iso: str
    country_name: str
    score_total: float
    score_level: str
    consulted_at: datetime
    updated_at: datetime | None = None


class UpdateSupplierRiskRequest(BaseModel):
    notes: str | None = None
    score_total: float | None = None
    score_level: str | None = None
    capital: str | None = None
    region: str | None = None
    subregion: str | None = None
    landlocked: bool | None = None
    currencies: list[str] | None = None


class MessageResponse(BaseModel):
    message: str
