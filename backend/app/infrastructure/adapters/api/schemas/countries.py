"""Country catalog schemas."""

from pydantic import BaseModel, Field


class CountryOption(BaseModel):
    name: str
    iso2: str
    iso3: str


class CountryListResponse(BaseModel):
    countries: list[CountryOption] = Field(default_factory=list)
    total: int = 0
