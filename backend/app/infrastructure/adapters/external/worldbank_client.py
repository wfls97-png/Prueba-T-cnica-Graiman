"""Outbound adapter: World Bank WGI Political Stability client."""

import httpx

from app.domain.exceptions import ExternalServiceError, ExternalServiceTimeoutError
from app.domain.ports.political_stability_provider import (
    PoliticalStability,
    PoliticalStabilityProvider,
)


class WorldBankClient(PoliticalStabilityProvider):
    """HTTP client for World Bank GOV_WGI_PV.EST indicator.

    World Bank country codes: prefer ISO alpha-2 (EC, CO). ISO alpha-3 (ECU, COL)
    also works as fallback.
    """

    INDICATOR = "GOV_WGI_PV.EST"

    def __init__(self, base_url: str, timeout_seconds: float = 10.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    async def get_latest(self, iso_code: str) -> PoliticalStability:
        code = iso_code.upper().strip()
        url = f"{self._base_url}/v2/country/{code}/indicator/{self.INDICATOR}"
        params = {"format": "json", "per_page": 60}

        try:
            async with httpx.AsyncClient(
                timeout=self._timeout,
                follow_redirects=True,
            ) as client:
                response = await client.get(
                    url,
                    params=params,
                    headers={"Accept": "application/json"},
                )
        except httpx.TimeoutException as exc:
            raise ExternalServiceTimeoutError("worldbank") from exc
        except httpx.HTTPError as exc:
            raise ExternalServiceError("worldbank", str(exc)) from exc

        if response.status_code >= 400:
            raise ExternalServiceError(
                "worldbank",
                f"respuesta HTTP {response.status_code}: {response.text[:200]}",
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise ExternalServiceError(
                "worldbank",
                "la respuesta no es un JSON válido",
            ) from exc

        # Error envelope: [{"message":[...]}]
        if (
            isinstance(payload, list)
            and payload
            and isinstance(payload[0], dict)
            and "message" in payload[0]
            and "page" not in payload[0]
        ):
            raise ExternalServiceError(
                "worldbank",
                f"código de país o indicador inválido para {code}",
            )

        if not isinstance(payload, list) or len(payload) < 2:
            return PoliticalStability(iso_code=code, year=None, value=None)

        rows = payload[1]
        if rows is None or not isinstance(rows, list):
            return PoliticalStability(iso_code=code, year=None, value=None)

        # API returns newest-first; pick first non-null value.
        for row in rows:
            if not isinstance(row, dict):
                continue
            value = row.get("value")
            if value is None:
                continue
            try:
                return PoliticalStability(
                    iso_code=code,
                    year=str(row.get("date")) if row.get("date") is not None else None,
                    value=float(value),
                )
            except (TypeError, ValueError):
                continue

        return PoliticalStability(iso_code=code, year=None, value=None)
