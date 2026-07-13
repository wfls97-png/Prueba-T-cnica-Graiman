"""Outbound port: persistence for supplier-risk consultations."""

from abc import ABC, abstractmethod

from app.domain.entities.supplier_risk import SupplierRisk


class SupplierRiskRepository(ABC):
    """CRUD contract for locally stored supplier-risk records."""

    @abstractmethod
    async def upsert(self, risk: SupplierRisk) -> SupplierRisk:
        raise NotImplementedError

    @abstractmethod
    async def get_by_iso_code(self, iso_code: str) -> SupplierRisk | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_name_or_iso(self, query: str) -> SupplierRisk | None:
        raise NotImplementedError

    @abstractmethod
    async def list_history(self) -> list[SupplierRisk]:
        raise NotImplementedError

    @abstractmethod
    async def update(self, risk: SupplierRisk) -> SupplierRisk:
        raise NotImplementedError

    @abstractmethod
    async def delete(self, iso_code: str) -> None:
        raise NotImplementedError
