"""Use case: update local editable fields on a stored consultation."""

from app.application.dto.supplier_risk_dto import SupplierRiskDTO
from app.application.mappers import to_supplier_risk_dto
from app.domain.exceptions import RecordNotFoundError
from app.domain.ports.supplier_risk_repository import SupplierRiskRepository
from app.domain.value_objects.risk_score import RiskScore


class UpdateSupplierRiskUseCase:
    def __init__(self, risk_repository: SupplierRiskRepository) -> None:
        self._risk_repository = risk_repository

    async def execute(
        self,
        iso_code: str,
        *,
        fields: dict,
    ) -> SupplierRiskDTO:
        existing = await self._risk_repository.get_by_iso_code(iso_code)
        if existing is None:
            raise RecordNotFoundError(iso_code)

        if "notes" in fields:
            existing.notes = fields["notes"]
        if "capital" in fields:
            existing.capital = fields["capital"]
        if "region" in fields:
            existing.region = fields["region"]
        if "subregion" in fields:
            existing.subregion = fields["subregion"]
        if "landlocked" in fields and fields["landlocked"] is not None:
            existing.landlocked = bool(fields["landlocked"])
        if "currencies" in fields and fields["currencies"] is not None:
            existing.currencies = list(fields["currencies"])

        if "score_total" in fields and fields["score_total"] is not None:
            total = float(fields["score_total"])
            if "score_level" in fields and fields["score_level"]:
                level = str(fields["score_level"])
                existing.score = RiskScore(total=total, level=level)
            else:
                existing.score = RiskScore.from_total(total)
        elif "score_level" in fields and fields["score_level"]:
            existing.score = RiskScore(
                total=existing.score.total,
                level=str(fields["score_level"]),
            )

        # Mark manual override in breakdown for transparency.
        breakdown = dict(existing.breakdown or {})
        breakdown["manual_override"] = {
            "applied": True,
            "fields": sorted(fields.keys()),
        }
        existing.breakdown = breakdown

        updated = await self._risk_repository.update(existing)
        return to_supplier_risk_dto(updated)
