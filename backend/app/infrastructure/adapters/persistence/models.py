"""SQLAlchemy ORM models."""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.config.database import Base


class CountryRiskConsultationModel(Base):
    __tablename__ = "country_risk_consultations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    iso_alpha2: Mapped[str] = mapped_column(String(2), unique=True, index=True)
    iso_alpha3: Mapped[str] = mapped_column(String(3), default="")
    name: Mapped[str] = mapped_column(String(255), index=True)
    region: Mapped[str | None] = mapped_column(String(128), nullable=True)
    subregion: Mapped[str | None] = mapped_column(String(128), nullable=True)
    capital: Mapped[str | None] = mapped_column(String(128), nullable=True)
    landlocked: Mapped[bool] = mapped_column(Boolean, default=False)
    borders_json: Mapped[str] = mapped_column(Text, default="[]")
    currencies_json: Mapped[str] = mapped_column(Text, default="[]")
    score_total: Mapped[float] = mapped_column(Float, default=0.0)
    score_level: Mapped[str] = mapped_column(String(32), default="low")
    breakdown_json: Mapped[str] = mapped_column(Text, default="{}")
    political_stability: Mapped[float | None] = mapped_column(Float, nullable=True)
    political_stability_year: Mapped[str | None] = mapped_column(String(8), nullable=True)
    fx_volatility_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_country_json: Mapped[str] = mapped_column(Text, default="{}")
    consulted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
