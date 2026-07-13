"""Outbound port: external country data provider."""

from abc import ABC, abstractmethod

from app.domain.entities.country import Country


class CountryDataProvider(ABC):
    """Fetches country information from an external source."""

    @abstractmethod
    async def search(self, query: str) -> Country:
        """Return country data for a name or ISO code query."""
        raise NotImplementedError
