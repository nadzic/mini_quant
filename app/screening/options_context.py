from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.db.models import OptionsSnapshot, VixSnapshot
from app.screening.types import RuleOutcome


@dataclass(frozen=True)
class OptionsThresholds:
    max_iv_rank_preferred: Decimal = Decimal("0.60")
    max_iv_percentile_preferred: Decimal = Decimal("0.60")
    min_delta: Decimal = Decimal("0.65")
    max_delta: Decimal = Decimal("0.80")
    min_expiry_months: int = 12
    max_expiry_months: int = 16


def evaluate_options_context(
    options_snapshot: OptionsSnapshot,
    vix_snapshot: VixSnapshot,
    thresholds: OptionsThresholds | None = None,
) -> list[RuleOutcome]:
    cfg = thresholds or OptionsThresholds()
    is_calm = vix_snapshot.regime == "calm"
    iv_ok = (
        options_snapshot.iv_rank <= cfg.max_iv_rank_preferred
        and options_snapshot.iv_percentile <= cfg.max_iv_percentile_preferred
    )
    delta_ok = cfg.min_delta <= options_snapshot.target_delta <= cfg.max_delta
    tenor_ok = cfg.min_expiry_months <= options_snapshot.suggested_expiry_months <= cfg.max_expiry_months

    return [
        RuleOutcome(
            passed=is_calm,
            reason_code="VOL_REGIME_VIX",
            message=f"VIX={vix_snapshot.close:.2f}, regime={vix_snapshot.regime}",
            source="options",
            score=1.0 if is_calm else 0.5,
        ),
        RuleOutcome(
            passed=iv_ok,
            reason_code="VOL_IV_RELATIVE_HISTORY",
            message=(
                f"IV rank={options_snapshot.iv_rank:.2f}, "
                f"IV pct={options_snapshot.iv_percentile:.2f}, preferred<=0.60"
            ),
            source="options",
            score=1.0 if iv_ok else 0.3,
        ),
        RuleOutcome(
            passed=tenor_ok,
            reason_code="LEAPS_TENOR_TARGET",
            message=(
                f"Suggested expiry={options_snapshot.suggested_expiry_months} months "
                f"(target {cfg.min_expiry_months}-{cfg.max_expiry_months})"
            ),
            source="options",
            score=1.0 if tenor_ok else 0.0,
        ),
        RuleOutcome(
            passed=delta_ok,
            reason_code="LEAPS_DELTA_TARGET",
            message=f"Target delta={options_snapshot.target_delta:.2f} (range 0.65-0.80)",
            source="options",
            score=1.0 if delta_ok else 0.0,
        ),
    ]
