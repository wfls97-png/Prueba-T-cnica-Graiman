"""FastAPI dependency providers."""

from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.evaluate_supplier_risk import EvaluateSupplierRiskService
from app.application.use_cases.compare_supplier_risk import CompareSupplierRiskUseCase
from app.application.use_cases.delete_supplier_risk import DeleteSupplierRiskUseCase
from app.application.use_cases.get_history import GetHistoryUseCase
from app.application.use_cases.get_supplier_risk import GetSupplierRiskUseCase
from app.application.use_cases.refresh_supplier_risk import RefreshSupplierRiskUseCase
from app.application.use_cases.update_supplier_risk import UpdateSupplierRiskUseCase
from app.infrastructure.adapters.external.frankfurter_client import FrankfurterClient
from app.infrastructure.adapters.external.restcountries_client import RestCountriesClient
from app.infrastructure.adapters.external.worldbank_client import WorldBankClient
from app.infrastructure.adapters.persistence.supplier_risk_repository import (
    SqlAlchemySupplierRiskRepository,
)
from app.infrastructure.config.database import get_session
from app.infrastructure.config.settings import settings
from app.domain.services.risk_score_calculator import RiskScoreCalculator


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_session():
        yield session


def get_country_provider() -> RestCountriesClient:
    return RestCountriesClient(
        base_url=settings.restcountries_base_url,
        api_key=settings.restcountries_api_key,
        timeout_seconds=settings.http_timeout_seconds,
    )


def get_fx_provider() -> FrankfurterClient:
    return FrankfurterClient(
        base_url=settings.frankfurter_base_url,
        timeout_seconds=settings.http_timeout_seconds,
    )


def get_political_provider() -> WorldBankClient:
    return WorldBankClient(
        base_url=settings.worldbank_base_url,
        timeout_seconds=settings.worldbank_timeout_seconds,
    )


def get_evaluator(
    session: AsyncSession = Depends(get_db_session),
) -> EvaluateSupplierRiskService:
    return EvaluateSupplierRiskService(
        country_provider=get_country_provider(),
        fx_provider=get_fx_provider(),
        political_provider=get_political_provider(),
        risk_repository=SqlAlchemySupplierRiskRepository(session),
        calculator=RiskScoreCalculator(),
    )


def get_supplier_risk_uc(
    evaluator: EvaluateSupplierRiskService = Depends(get_evaluator),
) -> GetSupplierRiskUseCase:
    return GetSupplierRiskUseCase(evaluator)


def get_compare_uc(
    evaluator: EvaluateSupplierRiskService = Depends(get_evaluator),
) -> CompareSupplierRiskUseCase:
    return CompareSupplierRiskUseCase(evaluator)


def get_refresh_uc(
    evaluator: EvaluateSupplierRiskService = Depends(get_evaluator),
) -> RefreshSupplierRiskUseCase:
    return RefreshSupplierRiskUseCase(evaluator)


def get_history_uc(
    session: AsyncSession = Depends(get_db_session),
) -> GetHistoryUseCase:
    return GetHistoryUseCase(SqlAlchemySupplierRiskRepository(session))


def get_update_uc(
    session: AsyncSession = Depends(get_db_session),
) -> UpdateSupplierRiskUseCase:
    return UpdateSupplierRiskUseCase(SqlAlchemySupplierRiskRepository(session))


def get_delete_uc(
    session: AsyncSession = Depends(get_db_session),
) -> DeleteSupplierRiskUseCase:
    return DeleteSupplierRiskUseCase(SqlAlchemySupplierRiskRepository(session))
