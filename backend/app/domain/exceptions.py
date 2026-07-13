"""Excepciones de dominio / aplicación mapeadas a HTTP por la capa API."""

SERVICE_LABELS = {
    "restcountries": "RestCountries",
    "frankfurter": "Frankfurter (tipo de cambio)",
    "worldbank": "Banco Mundial",
}


class DomainError(Exception):
    """Error base de dominio."""


class CountryNotFoundError(DomainError):
    def __init__(self, query: str) -> None:
        self.query = query
        super().__init__(f"No se encontró el país: {query}")


class ExternalServiceError(DomainError):
    def __init__(self, service: str, detail: str) -> None:
        self.service = service
        self.detail = detail
        label = SERVICE_LABELS.get(service, service)
        super().__init__(f"Error en el servicio externo {label}: {detail}")


class ExternalServiceTimeoutError(ExternalServiceError):
    def __init__(self, service: str) -> None:
        super().__init__(service, "la solicitud excedió el tiempo de espera")


class RecordNotFoundError(DomainError):
    def __init__(self, iso_code: str) -> None:
        self.iso_code = iso_code
        super().__init__(
            f"No existe un registro local para el código ISO: {iso_code.upper()}"
        )
