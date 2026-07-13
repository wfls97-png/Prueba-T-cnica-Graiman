"""Outbound adapter: Frankfurter FX rates client."""

from datetime import date, datetime, timedelta, timezone

import httpx

from app.domain.exceptions import ExternalServiceError, ExternalServiceTimeoutError
from app.domain.ports.fx_rate_provider import FxRatePoint, FxRateProvider


class FrankfurterClient(FxRateProvider):
    """HTTP client for https://api.frankfurter.dev."""

    def __init__(self, base_url: str, timeout_seconds: float = 10.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds

    async def get_rate_history(
        self,
        quote: str,
        *,
        base: str = "USD",
        days: int = 30,
    ) -> list[FxRatePoint]:
        quote = quote.upper().strip()
        base = base.upper().strip()
        if quote == base:
            return []

        end = datetime.now(timezone.utc).date()
        start = end - timedelta(days=days)
        url = f"{self._base_url}/v2/rates"
        params = {
            "from": start.isoformat(),
            "to": end.isoformat(),
            "base": base,
            "quotes": quote,
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.get(url, params=params)
        except httpx.TimeoutException as exc:
            raise ExternalServiceTimeoutError("frankfurter") from exc
        except httpx.HTTPError as exc:
            raise ExternalServiceError("frankfurter", str(exc)) from exc

        if response.status_code == 404:
            return []
        if response.status_code >= 400:
            # Unsupported currency pairs often return 4xx — treat as no data.
            if response.status_code < 500:
                return []
            raise ExternalServiceError(
                "frankfurter",
                f"respuesta HTTP {response.status_code}: {response.text[:200]}",
            )

        try:
            payload = response.json()
        except ValueError as exc:
            raise ExternalServiceError(
                "frankfurter",
                "la respuesta no es un JSON válido",
            ) from exc

        if not isinstance(payload, list):
            raise ExternalServiceError(
                "frankfurter",
                "formato de respuesta inesperado",
            )

        points: list[FxRatePoint] = []
        for item in payload:
            if not isinstance(item, dict):
                continue
            try:
                points.append(
                    FxRatePoint(
                        date=date.fromisoformat(item["date"][:10]),
                        base=item.get("base", base),
                        quote=item.get("quote", quote),
                        rate=float(item["rate"]),
                    )
                )
            except (KeyError, TypeError, ValueError):
                continue

        points.sort(key=lambda p: p.date)
        return points
