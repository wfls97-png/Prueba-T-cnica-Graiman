"""Use case: list previously consulted supplier risks."""

from app.application.dto.supplier_risk_dto import HistoryItemDTO
from app.application.mappers import to_history_item_dto
from app.domain.ports.supplier_risk_repository import SupplierRiskRepository


class GetHistoryUseCase:
    def __init__(self, risk_repository: SupplierRiskRepository) -> None:
        self._risk_repository = risk_repository

    async def execute(self) -> list[HistoryItemDTO]:
        records = await self._risk_repository.list_history()
        return [to_history_item_dto(item) for item in records]
