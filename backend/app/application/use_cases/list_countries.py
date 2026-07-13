"""Use case: list/filter ISO country catalog."""

import json
from functools import lru_cache
from pathlib import Path

from app.infrastructure.adapters.api.schemas.countries import CountryOption


@lru_cache(maxsize=1)
def _load_countries() -> list[CountryOption]:
    path = (
        Path(__file__).resolve().parents[2]
        / "infrastructure"
        / "data"
        / "countries_iso.json"
    )
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [CountryOption.model_validate(item) for item in raw]


class ListCountriesUseCase:
    def execute(self, query: str | None = None, *, limit: int = 30) -> list[CountryOption]:
        countries = _load_countries()
        q = (query or "").strip().lower()
        if q:
            countries = [
                c
                for c in countries
                if q in c.name.lower()
                or q == c.iso2.lower()
                or q == c.iso3.lower()
                or c.name.lower().startswith(q)
                or c.iso2.lower().startswith(q)
            ]
        return countries[: max(1, min(limit, 100))]
