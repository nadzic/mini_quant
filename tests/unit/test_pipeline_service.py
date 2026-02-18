from datetime import date

import pytest

from app.db.models import Watchlist
from app.services import pipeline


def test_ensure_default_ruleset_is_idempotent(db_session) -> None:
    first = pipeline.ensure_default_ruleset(db_session)
    second = pipeline.ensure_default_ruleset(db_session)
    assert first.id == second.id
    assert first.version == "v1.0.0"


def test_build_candidate_scores_returns_empty_without_vix(db_session) -> None:
    db_session.add(Watchlist(symbol="AAPL", is_active=True, include_in_candidates=True))
    db_session.commit()
    scored = pipeline.build_candidate_scores(db_session, as_of_date=date(2026, 2, 18))
    assert scored == []


def test_run_pipeline_raises_when_signal_only_disabled(db_session, monkeypatch) -> None:
    monkeypatch.setattr(pipeline.settings, "signal_only_mode", False)
    with pytest.raises(RuntimeError, match="Signal-only mode is disabled"):
        pipeline.run_pipeline(db_session, as_of_date=date(2026, 2, 18), top_n=5)
