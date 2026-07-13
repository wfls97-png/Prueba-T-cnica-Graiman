"""Use case: force refresh of a country risk snapshot."""

from app.application.dto.supplier_risk_dto import SupplierRiskDTO
from app.application.services.evaluate_supplier_risk import EvaluateSupplierRiskService


class RefreshSupplierRiskUseCase:
    def __init__(self, evaluator: EvaluateSupplierRiskService) -> None:
        self._evaluator = evaluator

    async def execute(self, country: str) -> SupplierRiskDTO:
        return await self._evaluator.evaluate(country, force_refresh=True)
