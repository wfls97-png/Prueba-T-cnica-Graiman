"""Outbound adapter: SQLAlchemy implementation of SupplierRiskRepository."""

import json
from datetime import datetime, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.supplier_risk import SupplierRisk
from app.domain.exceptions import RecordNotFoundError
from app.domain.ports.supplier_risk_repository import SupplierRiskRepository
from app.domain.value_objects.risk_score import RiskScore
from app.infrastructure.adapters.persistence.models import CountryRiskConsultationModel


class SqlAlchemySupplierRiskRepository(SupplierRiskRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def upsert(self, risk: SupplierRisk) -> SupplierRisk:
        existing = await self._get_model_by_iso(risk.country_iso)
        now = datetime.now(timezone.utc)

        if existing is None:
            model = CountryRiskConsultationModel()
            model.consulted_at = now
            self._session.add(model)
        else:
            model = existing

        self._apply_entity(model, risk, updated_at=now)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def get_by_iso_code(self, iso_code: str) -> SupplierRisk | None:
        model = await self._get_model_by_iso(iso_code)
        return self._to_entity(model) if model else None

    async def get_by_name_or_iso(self, query: str) -> SupplierRisk | None:
        q = query.strip()
        stmt = select(CountryRiskConsultationModel).where(
            (CountryRiskConsultationModel.iso_alpha2 == q.upper())
            | (CountryRiskConsultationModel.iso_alpha3 == q.upper())
            | (CountryRiskConsultationModel.name.ilike(q))
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def list_history(self) -> list[SupplierRisk]:
        stmt = select(CountryRiskConsultationModel).order_by(
            CountryRiskConsultationModel.consulted_at.desc()
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def update(self, risk: SupplierRisk) -> SupplierRisk:
        model = await self._get_model_by_iso(risk.country_iso)
        if model is None:
            raise RecordNotFoundError(risk.country_iso)
        now = datetime.now(timezone.utc)
        self._apply_entity(model, risk, updated_at=now)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def delete(self, iso_code: str) -> None:
        stmt = delete(CountryRiskConsultationModel).where(
            CountryRiskConsultationModel.iso_alpha2 == iso_code.upper()
        )
        result = await self._session.execute(stmt)
        await self._session.commit()
        if result.rowcount == 0:
            raise RecordNotFoundError(iso_code)

    async def _get_model_by_iso(
        self,
        iso_code: str,
    ) -> CountryRiskConsultationModel | None:
        stmt = select(CountryRiskConsultationModel).where(
            CountryRiskConsultationModel.iso_alpha2 == iso_code.upper()
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    def _apply_entity(
        self,
        model: CountryRiskConsultationModel,
        risk: SupplierRisk,
        *,
        updated_at: datetime,
    ) -> None:
        model.iso_alpha2 = risk.country_iso.upper()
        model.iso_alpha3 = risk.country_iso3.upper()
        model.name = risk.country_name
        model.region = risk.region
        model.subregion = risk.subregion
        model.capital = risk.capital
        model.landlocked = risk.landlocked
        model.borders_json = json.dumps(risk.borders)
        model.currencies_json = json.dumps(risk.currencies)
        model.score_total = float(risk.score.total)
        model.score_level = risk.score.level
        model.breakdown_json = json.dumps(risk.breakdown)
        model.political_stability = risk.political_stability
        model.political_stability_year = risk.political_stability_year
        model.fx_volatility_pct = risk.fx_volatility_pct
        model.notes = risk.notes
        model.raw_country_json = json.dumps(risk.raw_country_json)
        model.updated_at = updated_at
        if risk.consulted_at is not None:
            model.consulted_at = risk.consulted_at

    def _to_entity(self, model: CountryRiskConsultationModel) -> SupplierRisk:
        return SupplierRisk(
            id=model.id,
            country_iso=model.iso_alpha2,
            country_iso3=model.iso_alpha3,
            country_name=model.name,
            score=RiskScore(total=model.score_total, level=model.score_level),
            consulted_at=model.consulted_at,
            updated_at=model.updated_at,
            region=model.region,
            subregion=model.subregion,
            capital=model.capital,
            landlocked=model.landlocked,
            borders=json.loads(model.borders_json or "[]"),
            currencies=json.loads(model.currencies_json or "[]"),
            political_stability=model.political_stability,
            political_stability_year=model.political_stability_year,
            fx_volatility_pct=model.fx_volatility_pct,
            notes=model.notes,
            breakdown=json.loads(model.breakdown_json or "{}"),
            raw_country_json=json.loads(model.raw_country_json or "{}"),
        )
