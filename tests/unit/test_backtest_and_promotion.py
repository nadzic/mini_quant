from datetime import date

import pytest

from app.backtest.runner import ValidationSummary, _daterange, run_validation_window
from app.safety.promotion import evaluate_promotion_gate


def test_daterange_skips_weekends() -> None:
    days = _daterange(date(2026, 2, 16), date(2026, 2, 22))  # Mon..Sun
    assert [d.weekday() for d in days] == [0, 1, 2, 3, 4]
    assert len(days) == 5


def test_run_validation_window_rejects_invalid_mode(db_session) -> None:
    with pytest.raises(ValueError, match="mode must be backtest or forward_test"):
        run_validation_window(
            db=db_session,
            start_date=date(2026, 2, 18),
            end_date=date(2026, 2, 18),
            top_n=5,
            mode="paper",
        )


def test_run_validation_window_returns_zero_when_no_dates(db_session) -> None:
    summary = run_validation_window(
        db=db_session,
        start_date=date(2026, 2, 20),
        end_date=date(2026, 2, 18),
        top_n=5,
        mode="backtest",
    )
    assert summary.days_processed == 0
    assert summary.avg_candidates == 0.0
    assert summary.avg_score == 0.0
    assert summary.promotion_gate_passed is False


def test_promotion_gate_rules() -> None:
    too_few_days = ValidationSummary(
        mode="backtest",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 2, 14),
        days_processed=9,
        avg_candidates=4.0,
        avg_score=0.8,
        promotion_gate_passed=True,
    )
    assert evaluate_promotion_gate(too_few_days).passed is False

    low_candidates = ValidationSummary(
        mode="backtest",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 2, 18),
        days_processed=12,
        avg_candidates=2.5,
        avg_score=0.8,
        promotion_gate_passed=True,
    )
    assert evaluate_promotion_gate(low_candidates).passed is False

    low_score = ValidationSummary(
        mode="backtest",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 2, 18),
        days_processed=12,
        avg_candidates=4.0,
        avg_score=0.5,
        promotion_gate_passed=True,
    )
    assert evaluate_promotion_gate(low_score).passed is False

    good = ValidationSummary(
        mode="backtest",
        start_date=date(2026, 2, 1),
        end_date=date(2026, 2, 18),
        days_processed=12,
        avg_candidates=4.0,
        avg_score=0.7,
        promotion_gate_passed=True,
    )
    assert evaluate_promotion_gate(good).passed is True
