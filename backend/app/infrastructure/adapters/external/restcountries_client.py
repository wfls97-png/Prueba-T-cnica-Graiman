"""Outbound adapter: RestCountries v5 HTTP client."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import httpx

from app.domain.entities.country import Country
from app.domain.exceptions import (
    CountryNotFoundError,
    ExternalServiceError,
    ExternalServiceTimeoutError,
)
from app.domain.ports.country_data_provider import CountryDataProvider

_ISO2_RE = re.compile(r"^[A-Za-z]{2}$")
_ISO3_RE = re.compile(r"^[A-Za-z]{3}$")


@lru_cache(maxsize=1)
def _iso_catalog() -> tuple[dict[str, str], dict[str, str]]:
    """Local ISO → common name maps (RestCountries fuzzy search mishandles short codes)."""
    path = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "countries_iso.json"
    )
    raw = json.loads(path.read_text(encoding="utf-8"))
    by_iso2 = {item["iso2"].upper(): item["name"] for item in raw}
    by_iso3 = {item["iso3"].upper(): item["name"] for item in raw}
    return by_iso2, by_iso3


class RestCountriesClient(CountryDataProvider):
    """HTTP client for https://api.restcountries.com/countries/v5."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        timeout_seconds: float = 10.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._timeout = timeout_seconds

    async def search(self, query: str) -> Country:
        original = query.strip()
        if not original:
            raise CountryNotFoundError(query)

        search_term, expected_iso2, expected_iso3 = self._normalize_query(original)
        objects = await self._fetch_objects(search_term)

        # If ISO lookup by name still misses an exact code match, try the original token once.
        picked = self._pick_object(objects, expected_iso2, expected_iso3, original)
        if picked is None and search_term.casefold() != original.casefold():
            objects = await self._fetch_objects(original)
            picked = self._pick_object(objects, expected_iso2, expected_iso3, original)

        if picked is None:
            raise CountryNotFoundError(query)

        return self._map_object(picked)

    def _normalize_query(self, query: str) -> tuple[str, str | None, str | None]:
        by_iso2, by_iso3 = _iso_catalog()
        if _ISO2_RE.fullmatch(query):
            iso2 = query.upper()
            return by_iso2.get(iso2, query), iso2, None
        if _ISO3_RE.fullmatch(query):
            iso3 = query.upper()
            return by_iso3.get(iso3, query), None, iso3
        return query, None, None

    async def _fetch_objects(self, search_term: str) -> list[dict[str, Any]]:
        params = {"q": search_term, "pretty": 1}
        headers = {"Authorization": f"Bearer {self._api_key}"}
        url = f"{self._base_url}/countries/v5"

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.get(url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            raise ExternalServiceTimeoutError("restcountries") from exc
        except httpx.HTTPError as exc:
            raise ExternalServiceError("restcountries", str(exc)) from exc

        if response.status_code == 404:
            return []
        if response.status_code >= 400:
            raise ExternalServiceError(
                "restcountries",
                f"respuesta HTTP {response.status_code}: {response.text[:200]}",
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise ExternalServiceError(
                "restcountries",
                "la respuesta no es un JSON válido",
            ) from exc

        objects = (
            payload.get("data", {}).get("objects")
            if isinstance(payload, dict)
            else None
        )
        if not isinstance(objects, list):
            return []
        return [obj for obj in objects if isinstance(obj, dict)]

    def _pick_object(
        self,
        objects: list[dict[str, Any]],
        expected_iso2: str | None,
        expected_iso3: str | None,
        original_query: str,
    ) -> dict[str, Any] | None:
        if not objects:
            return None

        if expected_iso2:
            for obj in objects:
                if self._code(obj, "alpha_2") == expected_iso2:
                    return obj
        if expected_iso3:
            for obj in objects:
                if self._code(obj, "alpha_3") == expected_iso3:
                    return obj

        query_fold = original_query.casefold()
        for obj in objects:
            names = obj.get("names") or {}
            common = str(names.get("common") or "").casefold()
            official = str(names.get("official") or "").casefold()
            if query_fold and query_fold in {common, official}:
                if self._code(obj, "alpha_2"):
                    return obj

        for obj in objects:
            if self._code(obj, "alpha_2"):
                return obj

        return None

    @staticmethod
    def _code(obj: dict[str, Any], key: str) -> str:
        codes = obj.get("codes") or {}
        value = codes.get(key) or ""
        return str(value).upper()

    def _map_object(self, obj: dict[str, Any]) -> Country:
        codes = obj.get("codes") or {}
        names = obj.get("names") or {}
        capitals = obj.get("capitals") or []
        currencies = obj.get("currencies") or []
        area = obj.get("area") or {}
        flag = obj.get("flag") or {}

        capital_name = None
        if capitals:
            primary = next(
                (c for c in capitals if (c.get("attributes") or {}).get("primary")),
                capitals[0],
            )
            capital_name = primary.get("name")

        currency_codes = [
            c.get("code")
            for c in currencies
            if isinstance(c, dict) and c.get("code")
        ]

        iso2 = (codes.get("alpha_2") or "").upper()
        iso3 = (codes.get("alpha_3") or "").upper()
        if not iso2:
            raise ExternalServiceError(
                "restcountries",
                "falta el código ISO alpha-2 en la respuesta del país",
            )

        return Country(
            iso_code=iso2,
            iso_alpha3=iso3,
            name=names.get("common") or names.get("official") or iso2,
            region=obj.get("region"),
            subregion=obj.get("subregion"),
            capital=capital_name,
            borders=list(obj.get("borders") or []),
            landlocked=bool(obj.get("landlocked")),
            currencies=currency_codes,
            population=obj.get("population"),
            area=area.get("kilometers"),
            flag_emoji=flag.get("emoji"),
            raw_payload=obj,
        )
