"""Use case: delete a locally stored consultation."""

from app.domain.ports.supplier_risk_repository import SupplierRiskRepository


class DeleteSupplierRiskUseCase:
    def __init__(self, risk_repository: SupplierRiskRepository) -> None:
        self._risk_repository = risk_repository

    async def execute(self, iso_code: str) -> None:
        await self._risk_repository.delete(iso_code)
