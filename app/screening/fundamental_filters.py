from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.db.models import FundamentalSnapshot
from app.screening.types import RuleOutcome


@dataclass(frozen=True)
class FundamentalThresholds:
    min_margin_of_safety: Decimal = Decimal("0.25")
    max_net_debt_to_ebitda: Decimal = Decimal("3.00")
    min_interest_coverage: Decimal = Decimal("2.00")


def evaluate_fundamental_filters(
    snapshot: FundamentalSnapshot, thresholds: FundamentalThresholds | None = None
) -> list[RuleOutcome]:
    cfg = thresholds or FundamentalThresholds()
    outcomes: list[RuleOutcome] = []

    outcomes.append(
        RuleOutcome(
            passed=snapshot.fair_value_gap_pct >= cfg.min_margin_of_safety,
            reason_code="VALUE_MARGIN_OF_SAFETY",
            message=(
                f"Fair value gap {snapshot.fair_value_gap_pct:.2%} "
                f"(threshold {cfg.min_margin_of_safety:.2%})"
            ),
            source="fundamental",
            score=1.0 if snapshot.fair_value_gap_pct >= cfg.min_margin_of_safety else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=snapshot.net_debt_to_ebitda <= cfg.max_net_debt_to_ebitda,
            reason_code="RISK_DEBT_CONTROL",
            message=(
                f"Net debt/EBITDA {snapshot.net_debt_to_ebitda:.2f} "
                f"(max {cfg.max_net_debt_to_ebitda:.2f})"
            ),
            source="fundamental",
            score=1.0 if snapshot.net_debt_to_ebitda <= cfg.max_net_debt_to_ebitda else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=snapshot.interest_coverage >= cfg.min_interest_coverage,
            reason_code="RISK_INTEREST_COVERAGE",
            message=(
                f"Interest coverage {snapshot.interest_coverage:.2f} "
                f"(min {cfg.min_interest_coverage:.2f})"
            ),
            source="fundamental",
            score=1.0 if snapshot.interest_coverage >= cfg.min_interest_coverage else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=snapshot.fcf_positive,
            reason_code="QUALITY_FCF",
            message=f"FCF positive: {'yes' if snapshot.fcf_positive else 'no'}",
            source="fundamental",
            score=1.0 if snapshot.fcf_positive else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=not snapshot.dilution_flag,
            reason_code="RISK_DILUTION",
            message=f"Dilution flag: {'triggered' if snapshot.dilution_flag else 'clear'}",
            source="fundamental",
            score=1.0 if not snapshot.dilution_flag else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=not snapshot.earnings_volatility_flag,
            reason_code="RISK_EARNINGS_VOLATILITY",
            message=(
                "Earnings volatility flag: "
                f"{'triggered' if snapshot.earnings_volatility_flag else 'clear'}"
            ),
            source="fundamental",
            score=1.0 if not snapshot.earnings_volatility_flag else 0.0,
        )
    )
    outcomes.append(
        RuleOutcome(
            passed=not snapshot.style_risk_flag,
            reason_code="RISK_STYLE_FLAG",
            message=f"Style risk mirror flag: {'triggered' if snapshot.style_risk_flag else 'clear'}",
            source="fundamental",
            score=1.0 if not snapshot.style_risk_flag else 0.0,
        )
    )
    return outcomes
