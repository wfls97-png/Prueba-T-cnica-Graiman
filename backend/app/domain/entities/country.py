"""Country domain entity."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Country:
    """Core country aggregate used for supplier-risk evaluation."""

    iso_code: str
    iso_alpha3: str
    name: str
    region: str | None = None
    subregion: str | None = None
    capital: str | None = None
    borders: list[str] = field(default_factory=list)
    landlocked: bool = False
    currencies: list[str] = field(default_factory=list)
    population: int | None = None
    area: float | None = None
    flag_emoji: str | None = None
    raw_payload: dict[str, Any] = field(default_factory=dict)
