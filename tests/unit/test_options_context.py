from datetime import date
from decimal import Decimal

from app.db.models import OptionsSnapshot, VixSnapshot
from app.screening.options_context import OptionsThresholds, evaluate_options_context


def _options_snapshot() -> OptionsSnapshot:
    return OptionsSnapshot(
        symbol="AAPL",
        as_of_date=date(2026, 2, 18),
        iv=Decimal("0.35"),
        iv_rank=Decimal("0.40"),
        iv_percentile=Decimal("0.45"),
        suggested_expiry_months=14,
        target_delta=Decimal("0.70"),
    )


def test_options_context_all_passes_in_calm_regime() -> None:
    options = _options_snapshot()
    vix = VixSnapshot(as_of_date=options.as_of_date, close=Decimal("18.2"), regime="calm")

    outcomes = evaluate_options_context(options, vix)

    assert len(outcomes) == 4
    assert all(o.passed for o in outcomes)
    assert {o.reason_code for o in outcomes} == {
        "VOL_REGIME_VIX",
        "VOL_IV_RELATIVE_HISTORY",
        "LEAPS_TENOR_TARGET",
        "LEAPS_DELTA_TARGET",
    }


def test_options_context_threshold_failures() -> None:
    options = _options_snapshot()
    options.iv_rank = Decimal("0.95")
    options.iv_percentile = Decimal("0.95")
    options.suggested_expiry_months = 10
    options.target_delta = Decimal("0.50")
    vix = VixSnapshot(as_of_date=options.as_of_date, close=Decimal("30.0"), regime="stress")

    outcomes = evaluate_options_context(options, vix, thresholds=OptionsThresholds())
    outcome_by_code = {o.reason_code: o for o in outcomes}

    assert outcome_by_code["VOL_REGIME_VIX"].passed is False
    assert outcome_by_code["VOL_IV_RELATIVE_HISTORY"].passed is False
    assert outcome_by_code["LEAPS_TENOR_TARGET"].passed is False
    assert outcome_by_code["LEAPS_DELTA_TARGET"].passed is False
