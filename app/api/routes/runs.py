from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import SignalCandidate, SignalReason, SignalRun
from app.db.session import get_db

router = APIRouter(tags=["runs"])


@router.get("/runs/latest")
def latest_run(db: Session = Depends(get_db)) -> dict:
    run = db.scalar(select(SignalRun).order_by(SignalRun.run_at.desc()).limit(1))
    if not run:
        raise HTTPException(status_code=404, detail="No signal runs found")
    return _serialize_run(db, run)


@router.get("/runs/{run_id}")
def get_run(run_id: int, db: Session = Depends(get_db)) -> dict:
    run = db.get(SignalRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return _serialize_run(db, run)


def _serialize_run(db: Session, run: SignalRun) -> dict:
    candidates = db.scalars(
        select(SignalCandidate)
        .where(SignalCandidate.signal_run_id == run.id)
        .order_by(SignalCandidate.rank.asc())
    ).all()
    serialized_candidates = []
    for candidate in candidates:
        reasons = db.scalars(
            select(SignalReason).where(SignalReason.signal_candidate_id == candidate.id)
        ).all()
        serialized_candidates.append(
            {
                "symbol": candidate.symbol,
                "rank": candidate.rank,
                "composite_score": float(candidate.composite_score),
                "valuation_score": float(candidate.valuation_score),
                "risk_score": float(candidate.risk_score),
                "technical_score": float(candidate.technical_score),
                "volatility_score": float(candidate.volatility_score),
                "reasons": [
                    {"code": r.reason_code, "message": r.message, "source": r.source}
                    for r in reasons
                ],
            }
        )
    return {
        "run_id": run.id,
        "run_at": run.run_at.isoformat(),
        "as_of_date": run.as_of_date.isoformat(),
        "status": run.status,
        "top_n": run.top_n,
        "signal_only_mode": run.signal_only_mode,
        "notes": run.notes,
        "candidates": serialized_candidates,
    }
