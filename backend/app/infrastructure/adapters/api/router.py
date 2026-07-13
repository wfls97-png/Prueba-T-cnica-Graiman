"""Inbound adapter: HTTP routes for supplier risk."""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.dto.supplier_risk_dto import (
    CompareSupplierRiskDTO,
    HistoryItemDTO,
    SupplierRiskDTO,
)
from app.application.use_cases.compare_supplier_risk import CompareSupplierRiskUseCase
from app.application.use_cases.delete_supplier_risk import DeleteSupplierRiskUseCase
from app.application.use_cases.get_history import GetHistoryUseCase
from app.application.use_cases.get_supplier_risk import GetSupplierRiskUseCase
from app.application.use_cases.list_countries import ListCountriesUseCase
from app.application.use_cases.refresh_supplier_risk import RefreshSupplierRiskUseCase
from app.application.use_cases.update_supplier_risk import UpdateSupplierRiskUseCase
from app.infrastructure.adapters.api.dependencies import (
    get_compare_uc,
    get_delete_uc,
    get_history_uc,
    get_refresh_uc,
    get_supplier_risk_uc,
    get_update_uc,
)
from app.infrastructure.adapters.api.schemas.countries import CountryListResponse
from app.infrastructure.adapters.api.schemas.supplier_risk import (
    CompareSupplierRiskResponse,
    HistoryItemResponse,
    MessageResponse,
    SupplierRiskResponse,
    UpdateSupplierRiskRequest,
)

router = APIRouter(prefix="/supplier-risk", tags=["supplier-risk"])
countries_router = APIRouter(tags=["countries"])


def _to_response(dto: SupplierRiskDTO) -> SupplierRiskResponse:
    return SupplierRiskResponse(
        country_iso=dto.country_iso,
        country_iso3=dto.country_iso3,
        country_name=dto.country_name,
        score_total=dto.score_total,
        score_level=dto.score_level,
        consulted_at=dto.consulted_at,
        updated_at=dto.updated_at,
        region=dto.region,
        subregion=dto.subregion,
        capital=dto.capital,
        landlocked=dto.landlocked,
        borders=dto.borders,
        currencies=dto.currencies,
        political_stability=dto.political_stability,
        political_stability_year=dto.political_stability_year,
        fx_volatility_pct=dto.fx_volatility_pct,
        notes=dto.notes,
        breakdown=dto.breakdown,
    )


def _to_history(dto: HistoryItemDTO) -> HistoryItemResponse:
    return HistoryItemResponse(
        country_iso=dto.country_iso,
        country_name=dto.country_name,
        score_total=dto.score_total,
        score_level=dto.score_level,
        consulted_at=dto.consulted_at,
        updated_at=dto.updated_at,
    )


@countries_router.get("/countries", response_model=CountryListResponse)
async def list_countries(
    q: str | None = Query(default=None, description="Filtro por nombre o código ISO"),
    limit: int = Query(default=30, ge=1, le=100),
) -> CountryListResponse:
    items = ListCountriesUseCase().execute(q, limit=limit)
    return CountryListResponse(countries=items, total=len(items))


@router.get("/history", response_model=list[HistoryItemResponse])
async def get_history(
    use_case: GetHistoryUseCase = Depends(get_history_uc),
) -> list[HistoryItemResponse]:
    items = await use_case.execute()
    return [_to_history(item) for item in items]


@router.get("/compare", response_model=CompareSupplierRiskResponse)
async def compare_countries(
    countries: str | None = Query(
        default=None,
        description="Países separados por coma (nombres o códigos ISO), entre 2 y 10",
        examples=["Ecuador,Vietnam,China,Peru"],
    ),
    use_case: CompareSupplierRiskUseCase = Depends(get_compare_uc),
) -> CompareSupplierRiskResponse:
    if countries is None or not countries.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                "El parámetro 'countries' es obligatorio. "
                "Ejemplo: /supplier-risk/compare?countries=Ecuador,Vietnam,China,Peru"
            ),
        )

    queries = [part.strip() for part in countries.split(",") if part.strip()]
    if len(queries) < 2 or len(queries) > 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Debes indicar entre 2 y 10 países en el parámetro countries",
        )
    result: CompareSupplierRiskDTO = await use_case.execute(queries)
    return CompareSupplierRiskResponse(
        countries=[_to_response(item) for item in result.countries]
    )


@router.get("/{country}", response_model=SupplierRiskResponse)
async def get_supplier_risk(
    country: str,
    use_case: GetSupplierRiskUseCase = Depends(get_supplier_risk_uc),
) -> SupplierRiskResponse:
    dto = await use_case.execute(country)
    return _to_response(dto)


@router.put("/{country}", response_model=SupplierRiskResponse)
async def refresh_supplier_risk(
    country: str,
    use_case: RefreshSupplierRiskUseCase = Depends(get_refresh_uc),
) -> SupplierRiskResponse:
    dto = await use_case.execute(country)
    return _to_response(dto)


@router.patch("/{iso}", response_model=SupplierRiskResponse)
async def update_supplier_risk(
    iso: str,
    body: UpdateSupplierRiskRequest,
    use_case: UpdateSupplierRiskUseCase = Depends(get_update_uc),
) -> SupplierRiskResponse:
    fields = body.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Debes enviar al menos un campo para actualizar",
        )
    if "score_level" in fields and fields["score_level"] is not None:
        level = str(fields["score_level"]).lower()
        if level not in {"low", "medium", "high"}:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="score_level debe ser low, medium o high",
            )
        fields["score_level"] = level
    dto = await use_case.execute(iso, fields=fields)
    return _to_response(dto)


@router.delete("/{iso}", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def delete_supplier_risk(
    iso: str,
    use_case: DeleteSupplierRiskUseCase = Depends(get_delete_uc),
) -> MessageResponse:
    await use_case.execute(iso)
    return MessageResponse(message=f"Registro local eliminado para {iso.upper()}")
