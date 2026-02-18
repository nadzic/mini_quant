from __future__ import annotations

import json
from datetime import date
from typing import TypeVar

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.db.models import (
    FundamentalSnapshot,
    MarketSnapshot,
    OptionsSnapshot,
    RulesetVersion,
    SignalCandidate,
    SignalReason,
    SignalRun,
    VixSnapshot,
)
from app.scoring.composite import ScoreBreakdown, rank_candidates, score_candidate
from app.screening.fundamental_filters import FundamentalThresholds, evaluate_fundamental_filters
from app.screening.options_context import OptionsThresholds, evaluate_options_context
from app.screening.technical_signals import TechnicalInputs, evaluate_technical_signals
from app.services.watchlist import get_candidate_symbols

settings = get_settings()
TModel = TypeVar("TModel")


def ensure_default_ruleset(db: Session) -> RulesetVersion:
    version = "v1.0.0"
    row = db.scalar(select(RulesetVersion).where(RulesetVersion.version == version))
    if row:
        return row

    cfg = {
        "fundamental": {
            "min_margin_of_safety": "0.25",
            "max_net_debt_to_ebitda": "3.00",
            "min_interest_coverage": "2.00",
        },
        "options": {
            "max_iv_rank_preferred": "0.60",
            "max_iv_percentile_preferred": "0.60",
            "min_delta": "0.65",
            "max_delta": "0.80",
            "min_expiry_months": 12,
            "max_expiry_months": 16,
        },
        "weights": {"valuation": 0.30, "risk": 0.25, "technical": 0.25, "volatility": 0.20},
    }
    row = RulesetVersion(version=version, config_json=json.dumps(cfg))
    db.add(row)
    db.flush()
    return row


def _get_latest_for_date(
    db: Session, model: type[TModel], symbol: str, as_of_date: date
) -> TModel | None:
    return db.scalar(
        select(model)
        .where(model.symbol == symbol, model.as_of_date == as_of_date)
        .limit(1)
    )


def _market_history(db: Session, symbol: str, as_of_date: date, n: int = 260) -> list[MarketSnapshot]:
    rows = db.scalars(
        select(MarketSnapshot)
        .where(MarketSnapshot.symbol == symbol, MarketSnapshot.as_of_date <= as_of_date)
        .order_by(desc(MarketSnapshot.as_of_date))
        .limit(n)
    ).all()
    return list(reversed(rows))


def build_candidate_scores(db: Session, as_of_date: date) -> list[ScoreBreakdown]:
    symbols = get_candidate_symbols(db)
    vix = db.scalar(select(VixSnapshot).where(VixSnapshot.as_of_date == as_of_date))
    if not vix:
        return []

    scored: list[ScoreBreakdown] = []
    for symbol in symbols:
        fundamentals = _get_latest_for_date(db, FundamentalSnapshot, symbol, as_of_date)
        options = _get_latest_for_date(db, OptionsSnapshot, symbol, as_of_date)
        market_history = _market_history(db, symbol, as_of_date)
        if not fundamentals or not options or not market_history:
            continue

        technical_inputs = TechnicalInputs(
            close_history=[float(row.close) for row in market_history],
            volume_history=[int(row.volume) for row in market_history],
        )
        outcomes = []
        outcomes.extend(
            evaluate_fundamental_filters(
                fundamentals,
                thresholds=FundamentalThresholds(),
            )
        )
        outcomes.extend(evaluate_technical_signals(technical_inputs))
        outcomes.extend(evaluate_options_context(options, vix, thresholds=OptionsThresholds()))
        scored.append(score_candidate(symbol=symbol, outcomes=outcomes))

    return scored


def persist_signal_run(
    db: Session,
    as_of_date: date,
    scored: list[ScoreBreakdown],
    top_n: int,
    notes: str | None = None,
) -> SignalRun:
    ruleset = ensure_default_ruleset(db)
    run = SignalRun(
        as_of_date=as_of_date,
        status="completed",
        top_n=top_n,
        ruleset_version_id=ruleset.id,
        signal_only_mode=settings.signal_only_mode,
        notes=notes,
    )
    db.add(run)
    db.flush()

    for rank, row in enumerate(rank_candidates(scored, top_n), start=1):
        candidate = SignalCandidate(
            signal_run_id=run.id,
            symbol=row.symbol,
            rank=rank,
            composite_score=row.composite_score,
            valuation_score=row.valuation_score,
            risk_score=row.risk_score,
            technical_score=row.technical_score,
            volatility_score=row.volatility_score,
        )
        db.add(candidate)
        db.flush()
        for outcome in row.outcomes:
            db.add(
                SignalReason(
                    signal_candidate_id=candidate.id,
                    reason_code=outcome.reason_code,
                    message=outcome.message,
                    source=outcome.source,
                )
            )

    return run


def run_pipeline(db: Session, as_of_date: date, top_n: int) -> SignalRun:
    if not settings.signal_only_mode:
        raise RuntimeError("Signal-only mode is disabled; refusing to run.")
    scored = build_candidate_scores(db=db, as_of_date=as_of_date)
    run = persist_signal_run(
        db=db,
        as_of_date=as_of_date,
        scored=scored,
        top_n=top_n,
        notes=f"Candidates processed={len(scored)}",
    )
    return run
