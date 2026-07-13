"""Outbound port: FX rate history provider."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class FxRatePoint:
    date: date
    base: str
    quote: str
    rate: float


class FxRateProvider(ABC):
    @abstractmethod
    async def get_rate_history(
        self,
        quote: str,
        *,
        base: str = "USD",
        days: int = 30,
    ) -> list[FxRatePoint]:
        """Return chronological FX rates for the quote currency."""
        raise NotImplementedError
