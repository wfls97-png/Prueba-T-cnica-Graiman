"""Outbound port: political stability indicator provider."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class PoliticalStability:
    iso_code: str
    year: str | None
    value: float | None


class PoliticalStabilityProvider(ABC):
    @abstractmethod
    async def get_latest(self, iso_code: str) -> PoliticalStability:
        """Return the latest non-null political stability estimate."""
        raise NotImplementedError
