"""Immutable risk score value object."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskScore:
    total: float
    level: str  # low | medium | high

    @staticmethod
    def from_total(total: float) -> "RiskScore":
        if total <= 1:
            level = "low"
        elif total <= 3:
            level = "medium"
        else:
            level = "high"
        return RiskScore(total=total, level=level)
