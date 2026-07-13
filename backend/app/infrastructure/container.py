"""Dependency injection helpers between ports and adapters."""

from app.infrastructure.adapters.external.frankfurter_client import FrankfurterClient
from app.infrastructure.adapters.external.restcountries_client import RestCountriesClient
from app.infrastructure.adapters.external.worldbank_client import WorldBankClient
from app.infrastructure.config.settings import settings


def build_restcountries_client() -> RestCountriesClient:
    return RestCountriesClient(
        base_url=settings.restcountries_base_url,
        api_key=settings.restcountries_api_key,
        timeout_seconds=settings.http_timeout_seconds,
    )


def build_frankfurter_client() -> FrankfurterClient:
    return FrankfurterClient(
        base_url=settings.frankfurter_base_url,
        timeout_seconds=settings.http_timeout_seconds,
    )


def build_worldbank_client() -> WorldBankClient:
    return WorldBankClient(
        base_url=settings.worldbank_base_url,
        timeout_seconds=settings.http_timeout_seconds,
    )
