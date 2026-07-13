"""Shared mappers between domain entities and application DTOs."""

from app.application.dto.supplier_risk_dto import HistoryItemDTO, SupplierRiskDTO
from app.domain.entities.supplier_risk import SupplierRisk


def to_supplier_risk_dto(entity: SupplierRisk) -> SupplierRiskDTO:
    return SupplierRiskDTO(
        country_iso=entity.country_iso,
        country_iso3=entity.country_iso3,
        country_name=entity.country_name,
        score_total=entity.score.total,
        score_level=entity.score.level,
        consulted_at=entity.consulted_at,
        updated_at=entity.updated_at,
        region=entity.region,
        subregion=entity.subregion,
        capital=entity.capital,
        landlocked=entity.landlocked,
        borders=list(entity.borders),
        currencies=list(entity.currencies),
        political_stability=entity.political_stability,
        political_stability_year=entity.political_stability_year,
        fx_volatility_pct=entity.fx_volatility_pct,
        notes=entity.notes,
        breakdown=dict(entity.breakdown),
    )


def to_history_item_dto(entity: SupplierRisk) -> HistoryItemDTO:
    return HistoryItemDTO(
        country_iso=entity.country_iso,
        country_name=entity.country_name,
        score_total=entity.score.total,
        score_level=entity.score.level,
        consulted_at=entity.consulted_at,
        updated_at=entity.updated_at,
    )
