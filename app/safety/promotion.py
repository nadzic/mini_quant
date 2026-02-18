from __future__ import annotations

from dataclasses import dataclass

from app.backtest.runner import ValidationSummary


@dataclass(frozen=True)
class PromotionGateResult:
    passed: bool
    reason: str


def evaluate_promotion_gate(summary: ValidationSummary) -> PromotionGateResult:
    if summary.days_processed < 10:
        return PromotionGateResult(False, "Need at least 10 trading days in validation window")
    if summary.avg_candidates < 3:
        return PromotionGateResult(False, "Average candidate count is below minimum threshold")
    if summary.avg_score < 0.55:
        return PromotionGateResult(False, "Average composite score is below quality threshold")
    return PromotionGateResult(True, "Promotion gate passed")
