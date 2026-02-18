from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.screening.types import RuleOutcome


@dataclass(frozen=True)
class ScoreBreakdown:
    symbol: str
    valuation_score: Decimal
    risk_score: Decimal
    technical_score: Decimal
    volatility_score: Decimal
    composite_score: Decimal
    outcomes: list[RuleOutcome]


def _avg(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def score_candidate(symbol: str, outcomes: list[RuleOutcome]) -> ScoreBreakdown:
    valuation = [o.score for o in outcomes if o.reason_code.startswith("VALUE")]
    risk = [o.score for o in outcomes if o.reason_code.startswith("RISK") or o.reason_code.startswith("QUALITY")]
    technical = [o.score for o in outcomes if o.source == "technical"]
    volatility = [o.score for o in outcomes if o.source == "options" or o.reason_code.startswith("VOL")]

    valuation_score = Decimal(f"{_avg(valuation):.4f}")
    risk_score = Decimal(f"{_avg(risk):.4f}")
    technical_score = Decimal(f"{_avg(technical):.4f}")
    volatility_score = Decimal(f"{_avg(volatility):.4f}")

    composite_raw = (
        float(valuation_score) * 0.30
        + float(risk_score) * 0.25
        + float(technical_score) * 0.25
        + float(volatility_score) * 0.20
    )
    composite_score = Decimal(f"{composite_raw:.4f}")
    return ScoreBreakdown(
        symbol=symbol,
        valuation_score=valuation_score,
        risk_score=risk_score,
        technical_score=technical_score,
        volatility_score=volatility_score,
        composite_score=composite_score,
        outcomes=outcomes,
    )


def rank_candidates(scored: list[ScoreBreakdown], top_n: int) -> list[ScoreBreakdown]:
    ranked = sorted(scored, key=lambda s: (s.composite_score, s.technical_score), reverse=True)
    return ranked[:top_n]
