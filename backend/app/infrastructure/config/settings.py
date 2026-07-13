"""Application settings loaded from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ROOT = Path(__file__).resolve().parents[3]
_ENV_FILE = _BACKEND_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Supplier Risk API"
    debug: bool = False
    database_url: str = "sqlite+aiosqlite:///./data/supplier_risk.db"
    restcountries_base_url: str = "https://api.restcountries.com"
    restcountries_api_key: str = ""
    frankfurter_base_url: str = "https://api.frankfurter.dev"
    worldbank_base_url: str = "https://api.worldbank.org"
    http_timeout_seconds: float = 10.0
    worldbank_timeout_seconds: float = 25.0
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
