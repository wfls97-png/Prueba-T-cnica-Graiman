"""Use case: compare supplier risk across countries."""

from app.application.dto.supplier_risk_dto import CompareSupplierRiskDTO
from app.application.services.evaluate_supplier_risk import EvaluateSupplierRiskService


class CompareSupplierRiskUseCase:
    def __init__(self, evaluator: EvaluateSupplierRiskService) -> None:
        self._evaluator = evaluator

    async def execute(self, country_queries: list[str]) -> CompareSupplierRiskDTO:
        results = []
        for query in country_queries:
            results.append(await self._evaluator.evaluate(query, force_refresh=False))
        return CompareSupplierRiskDTO(countries=results)
