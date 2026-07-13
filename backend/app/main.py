"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.exceptions import (
    CountryNotFoundError,
    DomainError,
    ExternalServiceError,
    ExternalServiceTimeoutError,
    RecordNotFoundError,
)
from app.infrastructure.adapters.api.router import (
    countries_router,
    router as supplier_risk_router,
)
from app.infrastructure.config.database import init_database
from app.infrastructure.config.settings import settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_database()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Panel de Riesgo de Proveedores Internacionales — Graiman",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(countries_router)
app.include_router(supplier_risk_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(CountryNotFoundError)
async def country_not_found_handler(
    _request: Request,
    exc: CountryNotFoundError,
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(RecordNotFoundError)
async def record_not_found_handler(
    _request: Request,
    exc: RecordNotFoundError,
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ExternalServiceTimeoutError)
async def external_timeout_handler(
    _request: Request,
    exc: ExternalServiceTimeoutError,
) -> JSONResponse:
    return JSONResponse(status_code=504, content={"detail": str(exc)})


@app.exception_handler(ExternalServiceError)
async def external_error_handler(
    _request: Request,
    exc: ExternalServiceError,
) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(exc)})


@app.exception_handler(DomainError)
async def domain_error_handler(
    _request: Request,
    exc: DomainError,
) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    traducciones = {
        "Field required": "campo obligatorio",
        "Input should be a valid string": "debe ser un texto válido",
        "value is not a valid integer": "debe ser un número entero válido",
    }
    errores = []
    for error in exc.errors():
        ubicacion = " -> ".join(str(part) for part in error.get("loc", []))
        mensaje_raw = error.get("msg", "dato inválido")
        mensaje = traducciones.get(mensaje_raw, mensaje_raw)
        errores.append(f"{ubicacion}: {mensaje}" if ubicacion else mensaje)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Error de validación en la solicitud",
            "errores": errores,
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    _request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    detail = exc.detail
    if isinstance(detail, str) and detail == "Not Found":
        detail = "Recurso no encontrado"
    elif isinstance(detail, str) and detail == "Method Not Allowed":
        detail = "Método no permitido"
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    _request: Request,
    _exc: Exception,
) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor. Intenta nuevamente más tarde."},
    )
