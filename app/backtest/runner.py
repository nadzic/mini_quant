from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.services.pipeline import run_pipeline


@dataclass(frozen=True)
class ValidationSummary:
    mode: str
    start_date: date
    end_date: date
    days_processed: int
    avg_candidates: float
    avg_score: float
    promotion_gate_passed: bool


def _daterange(start_date: date, end_date: date) -> list[date]:
    cur = start_date
    out: list[date] = []
    while cur <= end_date:
        if cur.weekday() < 5:
            out.append(cur)
        cur = cur + timedelta(days=1)
    return out


def run_validation_window(
    db: Session,
    start_date: date,
    end_date: date,
    top_n: int,
    mode: str = "backtest",
) -> ValidationSummary:
    if mode not in {"backtest", "forward_test"}:
        raise ValueError("mode must be backtest or forward_test")

    dates = _daterange(start_date, end_date)
    if not dates:
        return ValidationSummary(
            mode=mode,
            start_date=start_date,
            end_date=end_date,
            days_processed=0,
            avg_candidates=0.0,
            avg_score=0.0,
            promotion_gate_passed=False,
        )

    candidate_counts: list[int] = []
    avg_scores: list[float] = []

    for day in dates:
        run = run_pipeline(db=db, as_of_date=day, top_n=top_n)
        candidate_counts.append(len(run.candidates))
        day_scores = [float(c.composite_score) for c in run.candidates]
        avg_scores.append(sum(day_scores) / len(day_scores) if day_scores else 0.0)

    avg_candidates = sum(candidate_counts) / len(candidate_counts)
    avg_score = sum(avg_scores) / len(avg_scores)
    # Initial promotion gate: stable output and minimum average score quality.
    promotion_gate_passed = avg_candidates >= 3 and avg_score >= 0.55
    return ValidationSummary(
        mode=mode,
        start_date=start_date,
        end_date=end_date,
        days_processed=len(dates),
        avg_candidates=avg_candidates,
        avg_score=avg_score,
        promotion_gate_passed=promotion_gate_passed,
    )
