"""Use case: get supplier risk for a single country."""

from app.application.dto.supplier_risk_dto import SupplierRiskDTO
from app.application.services.evaluate_supplier_risk import EvaluateSupplierRiskService


class GetSupplierRiskUseCase:
    def __init__(self, evaluator: EvaluateSupplierRiskService) -> None:
        self._evaluator = evaluator

    async def execute(self, country: str) -> SupplierRiskDTO:
        return await self._evaluator.evaluate(country, force_refresh=False)
