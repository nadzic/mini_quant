from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.db.models import SignalCandidate, SignalReason, SignalRun

settings = get_settings()


def _reason_preview(db: Session, candidate_id: int) -> str:
    reasons = db.scalars(
        select(SignalReason).where(SignalReason.signal_candidate_id == candidate_id).limit(3)
    ).all()
    return " | ".join(reason.message for reason in reasons) if reasons else "No reasons captured"


def build_message(db: Session, run: SignalRun) -> str:
    candidates = db.scalars(
        select(SignalCandidate)
        .where(SignalCandidate.signal_run_id == run.id)
        .order_by(SignalCandidate.rank.asc())
    ).all()
    lines = [
        f"Mini Quant Daily LEAPS Candidates ({run.as_of_date.isoformat()})",
        f"Signal-only mode: {'ON' if run.signal_only_mode else 'OFF'}",
        "",
    ]
    for row in candidates:
        lines.append(
            (
                f"#{row.rank} {row.symbol} | score={float(row.composite_score):.3f} | "
                f"val={float(row.valuation_score):.2f} risk={float(row.risk_score):.2f} "
                f"tech={float(row.technical_score):.2f} vol={float(row.volatility_score):.2f}"
            )
        )
        lines.append(f"  why: {_reason_preview(db, row.id)}")
    return "\n".join(lines)


def send_message(db: Session, run: SignalRun) -> bool:
    # Implement telegram HTTP call once credentials are configured.
    # Returning False keeps the system safe for dry-runs and local testing.
    _ = build_message(db, run)
    if not settings.telegram_bot_token or not settings.telegram_chat_id:
        return False
    return False
