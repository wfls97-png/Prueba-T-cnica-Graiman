"""Orchestrates external fetches + score calculation + persistence."""

import asyncio
from datetime import datetime, timezone

from app.application.dto.supplier_risk_dto import SupplierRiskDTO
from app.application.mappers import to_supplier_risk_dto
from app.domain.entities.country import Country
from app.domain.entities.supplier_risk import SupplierRisk
from app.domain.exceptions import ExternalServiceError, ExternalServiceTimeoutError
from app.domain.ports.country_data_provider import CountryDataProvider
from app.domain.ports.fx_rate_provider import FxRatePoint, FxRateProvider
from app.domain.ports.political_stability_provider import PoliticalStabilityProvider
from app.domain.ports.supplier_risk_repository import SupplierRiskRepository
from app.domain.services.risk_score_calculator import RiskScoreCalculator


class EvaluateSupplierRiskService:
    def __init__(
        self,
        country_provider: CountryDataProvider,
        fx_provider: FxRateProvider,
        political_provider: PoliticalStabilityProvider,
        risk_repository: SupplierRiskRepository,
        calculator: RiskScoreCalculator | None = None,
    ) -> None:
        self._country_provider = country_provider
        self._fx_provider = fx_provider
        self._political_provider = political_provider
        self._risk_repository = risk_repository
        self._calculator = calculator or RiskScoreCalculator()

    async def evaluate(self, query: str, *, force_refresh: bool = False) -> SupplierRiskDTO:
        if not force_refresh:
            cached = await self._risk_repository.get_by_name_or_iso(query)
            if cached is not None and not self._is_incomplete_cache(cached):
                return to_supplier_risk_dto(cached)

        country = await self._country_provider.search(query)
        political_value, political_year, political_error, fx_rates, fx_skip = (
            await self._gather_signals(country)
        )
        score, breakdown, fx_volatility = self._calculator.calculate(
            country,
            political_stability=political_value,
            political_stability_year=political_year,
            political_stability_error=political_error,
            fx_rates=fx_rates,
            fx_skipped_reason=fx_skip,
        )

        now = datetime.now(timezone.utc)
        entity = SupplierRisk(
            country_iso=country.iso_code,
            country_iso3=country.iso_alpha3,
            country_name=country.name,
            score=score,
            consulted_at=now,
            updated_at=now,
            region=country.region,
            subregion=country.subregion,
            capital=country.capital,
            landlocked=country.landlocked,
            borders=list(country.borders),
            currencies=list(country.currencies),
            political_stability=political_value,
            political_stability_year=political_year,
            fx_volatility_pct=fx_volatility,
            breakdown=breakdown,
            raw_country_json=country.raw_payload,
        )
        saved = await self._risk_repository.upsert(entity)
        return to_supplier_risk_dto(saved)

    @staticmethod
    def _is_incomplete_cache(cached: SupplierRisk) -> bool:
        """Re-fetch when WB data was missing and we fell back to the static list."""
        if cached.political_stability is not None:
            return False
        geo = (cached.breakdown or {}).get("factors", {}).get("geopolitical_tension", {})
        return geo.get("source") == "static_fallback"

    async def _gather_signals(
        self,
        country: Country,
    ) -> tuple[
        float | None,
        str | None,
        str | None,
        list[FxRatePoint] | None,
        str | None,
    ]:
        political_task = asyncio.create_task(self._fetch_political(country))
        fx_task = asyncio.create_task(self._fetch_fx(country))
        (political_value, political_year, political_error), (fx_rates, fx_skip) = (
            await asyncio.gather(political_task, fx_task)
        )
        return political_value, political_year, political_error, fx_rates, fx_skip

    async def _fetch_political(
        self,
        country: Country,
    ) -> tuple[float | None, str | None, str | None]:
        # World Bank country path uses ISO alpha-2 (CO, EC). Alpha-3 only as fallback.
        codes_to_try = [country.iso_code]
        if country.iso_alpha3 and country.iso_alpha3.upper() != country.iso_code.upper():
            codes_to_try.append(country.iso_alpha3)

        last_error: str | None = None
        for code in codes_to_try:
            try:
                stability = await self._political_provider.get_latest(code)
                if stability.value is not None:
                    return stability.value, stability.year, None
                last_error = f"sin valor disponible para el código {code}"
            except ExternalServiceTimeoutError:
                last_error = f"tiempo de espera agotado al consultar {code}"
                # Do not burn another full timeout on alpha-3 if alpha-2 already timed out.
                break
            except ExternalServiceError as exc:
                last_error = f"{code}: {exc.detail}"
        return None, None, last_error

    async def _fetch_fx(
        self,
        country: Country,
    ) -> tuple[list[FxRatePoint] | None, str | None]:
        primary = country.currencies[0] if country.currencies else None
        if not primary or primary.upper() in RiskScoreCalculator.STABLE_CURRENCIES:
            return None, None
        try:
            fx_rates = await self._fx_provider.get_rate_history(primary)
            if not fx_rates:
                return None, "tipo_de_cambio_no_disponible_o_no_soportado"
            return fx_rates, None
        except (ExternalServiceTimeoutError, ExternalServiceError):
            return None, "error_en_proveedor_de_tipo_de_cambio"
