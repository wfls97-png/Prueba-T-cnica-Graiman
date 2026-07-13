"""Domain service: sourcing risk score calculation."""

from typing import Any

from app.domain.entities.country import Country
from app.domain.ports.fx_rate_provider import FxRatePoint
from app.domain.value_objects.risk_score import RiskScore


class RiskScoreCalculator:
    """Applies sourcing risk rules to a Country plus optional external signals."""

    # Static geopolitical tension fallback when World Bank is unavailable.
    GEOPOLITICAL_TENSION_REGIONS: frozenset[str] = frozenset(
        {
            "middle east",
            "western asia",
            "eastern europe",
            "central asia",
            "northern africa",
        }
    )
    GEOPOLITICAL_TENSION_SUBREGIONS: frozenset[str] = frozenset(
        {
            "middle east",
            "western asia",
            "eastern europe",
            "central asia",
            "northern africa",
            "caribbean",
        }
    )
    STABLE_CURRENCIES: frozenset[str] = frozenset({"USD", "EUR"})
    FEW_BORDERS_THRESHOLD = 2
    WB_TENSION_THRESHOLD = -0.5

    def calculate(
        self,
        country: Country,
        *,
        political_stability: float | None = None,
        political_stability_year: str | None = None,
        political_stability_error: str | None = None,
        fx_rates: list[FxRatePoint] | None = None,
        fx_skipped_reason: str | None = None,
    ) -> tuple[RiskScore, dict[str, Any], float | None]:
        breakdown: dict[str, Any] = {
            "summary": "",
            "factors": {},
            "inputs": {
                "iso_alpha2": country.iso_code,
                "iso_alpha3": country.iso_alpha3,
                "landlocked": country.landlocked,
                "borders_count": len(country.borders),
                "borders": country.borders,
                "region": country.region,
                "subregion": country.subregion,
                "currencies": country.currencies,
                "political_stability": political_stability,
                "political_stability_year": political_stability_year,
            },
        }

        total = 0.0

        landlocked_points = 2 if country.landlocked else 0
        total += landlocked_points
        breakdown["factors"]["landlocked"] = {
            "points": landlocked_points,
            "applied": country.landlocked,
            "rule": "+2 if landlocked (sin salida al mar)",
            "explanation": (
                "País sin costa: mayor riesgo logístico de exportación/importación."
                if country.landlocked
                else "País con salida al mar: no suma puntos."
            ),
        }

        few_borders = len(country.borders) <= self.FEW_BORDERS_THRESHOLD
        border_points = 1 if few_borders else 0
        total += border_points
        breakdown["factors"]["few_borders"] = {
            "points": border_points,
            "applied": few_borders,
            "borders_count": len(country.borders),
            "rule": f"+1 if borders <= {self.FEW_BORDERS_THRESHOLD}",
            "explanation": (
                f"Solo {len(country.borders)} frontera(s) terrestre(s): pocas rutas alternativas."
                if few_borders
                else f"{len(country.borders)} fronteras: hay rutas alternativas suficientes."
            ),
        }

        geo_points, geo_meta = self._geopolitical_points(
            country,
            political_stability,
            political_stability_year,
            political_stability_error,
        )
        total += geo_points
        breakdown["factors"]["geopolitical_tension"] = geo_meta

        fx_points, fx_volatility_pct, fx_meta = self._fx_points(
            country,
            fx_rates,
            fx_skipped_reason,
        )
        total += fx_points
        breakdown["factors"]["fx_volatility"] = fx_meta
        breakdown["inputs"]["fx_volatility_pct"] = fx_volatility_pct

        score = RiskScore.from_total(total)
        breakdown["score_total"] = score.total
        breakdown["score_level"] = score.level
        breakdown["summary"] = (
            f"Score {score.total} ({score.level}) = "
            f"landlocked {landlocked_points} + borders {border_points} + "
            f"geopolitical {geo_points} + fx {fx_points}"
        )
        return score, breakdown, fx_volatility_pct

    def _geopolitical_points(
        self,
        country: Country,
        political_stability: float | None,
        political_stability_year: str | None,
        political_stability_error: str | None,
    ) -> tuple[int, dict[str, Any]]:
        if political_stability is not None:
            applied = political_stability < self.WB_TENSION_THRESHOLD
            points = 1 if applied else 0
            return points, {
                "points": points,
                "applied": applied,
                "source": "world_bank",
                "indicator": "GOV_WGI_PV.EST",
                "iso_used": country.iso_code,
                "value": political_stability,
                "year": political_stability_year,
                "threshold": self.WB_TENSION_THRESHOLD,
                "rule": f"+1 if WGI Political Stability < {self.WB_TENSION_THRESHOLD}",
                "explanation": (
                    f"Estabilidad política {political_stability} ({political_stability_year}) "
                    f"está por debajo de {self.WB_TENSION_THRESHOLD}: hay tensión geopolítica."
                    if applied
                    else (
                        f"Estabilidad política {political_stability} ({political_stability_year}) "
                        f"está en o por encima de {self.WB_TENSION_THRESHOLD}: no suma tensión."
                    )
                ),
            }

        region = (country.region or "").strip().lower()
        subregion = (country.subregion or "").strip().lower()
        applied = (
            region in self.GEOPOLITICAL_TENSION_REGIONS
            or subregion in self.GEOPOLITICAL_TENSION_SUBREGIONS
        )
        points = 1 if applied else 0
        return points, {
            "points": points,
            "applied": applied,
            "source": "static_fallback",
            "region": country.region,
            "subregion": country.subregion,
            "world_bank_error": political_stability_error,
            "rule": "+1 if region/subregion in static tension list (WB unavailable)",
            "explanation": (
                "World Bank no entregó el indicador; se usó lista estática de regiones. "
                + (
                    f"Detalle: {political_stability_error}."
                    if political_stability_error
                    else "Sin valor WGI disponible."
                )
            ),
        }

    def _fx_points(
        self,
        country: Country,
        fx_rates: list[FxRatePoint] | None,
        fx_skipped_reason: str | None,
    ) -> tuple[int, float | None, dict[str, Any]]:
        primary = country.currencies[0] if country.currencies else None
        if primary is None:
            return 0, None, {
                "points": 0,
                "applied": False,
                "reason": "no_currency",
                "rule": "FX 0-2 by absolute % change over ~30 days",
                "explanation": "El país no reporta moneda; FX no aplica.",
            }

        if primary.upper() in self.STABLE_CURRENCIES:
            return 0, 0.0, {
                "points": 0,
                "applied": False,
                "reason": f"stable_currency:{primary.upper()}",
                "currency": primary.upper(),
                "rule": "FX skipped for USD/EUR",
                "explanation": f"Moneda {primary.upper()} considerada estable: +0 FX.",
            }

        if fx_skipped_reason:
            reasons = {
                "tipo_de_cambio_no_disponible_o_no_soportado": (
                    "Frankfurter no tiene datos para esta moneda."
                ),
                "error_en_proveedor_de_tipo_de_cambio": (
                    "Falló la consulta al proveedor de tipo de cambio."
                ),
                "fx_unavailable_or_unsupported": (
                    "Frankfurter no tiene datos para esta moneda."
                ),
                "fx_provider_error": (
                    "Falló la consulta al proveedor de tipo de cambio."
                ),
            }
            return 0, None, {
                "points": 0,
                "applied": False,
                "reason": fx_skipped_reason,
                "currency": primary.upper(),
                "rule": "FX 0-2 según variación absoluta % en ~30 días",
                "explanation": reasons.get(
                    fx_skipped_reason,
                    f"No se pudo calcular FX ({fx_skipped_reason}).",
                ),
            }

        if not fx_rates or len(fx_rates) < 2:
            return 0, None, {
                "points": 0,
                "applied": False,
                "reason": "insufficient_fx_data",
                "currency": primary.upper(),
                "rule": "FX 0-2 by absolute % change over ~30 days",
                "explanation": "Frankfurter no devolvió suficientes tasas para ~30 días.",
            }

        first = fx_rates[0].rate
        last = fx_rates[-1].rate
        if first == 0:
            return 0, None, {
                "points": 0,
                "applied": False,
                "reason": "invalid_base_rate",
                "currency": primary.upper(),
                "explanation": "Tasa base inválida (0).",
            }

        volatility_pct = abs((last - first) / first) * 100
        if volatility_pct < 5:
            points = 0
        elif volatility_pct <= 15:
            points = 1
        else:
            points = 2

        return points, round(volatility_pct, 4), {
            "points": points,
            "applied": points > 0,
            "currency": primary.upper(),
            "volatility_pct": round(volatility_pct, 4),
            "first_rate": first,
            "last_rate": last,
            "first_date": fx_rates[0].date.isoformat(),
            "last_date": fx_rates[-1].date.isoformat(),
            "rule": "<5% +0 | 5-15% +1 | >15% +2",
            "explanation": (
                f"Variación abs. de {primary.upper()} ≈ {volatility_pct:.2f}% "
                f"en ~30 días → +{points} punto(s)."
            ),
        }
