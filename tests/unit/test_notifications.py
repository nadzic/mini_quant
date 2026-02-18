from datetime import date
from decimal import Decimal

from app.db.models import RulesetVersion, SignalCandidate, SignalRun
from app.notifications import telegram


def test_build_message_handles_missing_reasons(db_session) -> None:
    ruleset = RulesetVersion(version="v-msg", config_json="{}")
    db_session.add(ruleset)
    db_session.flush()

    run = SignalRun(
        as_of_date=date(2026, 2, 18),
        status="completed",
        top_n=5,
        ruleset_version_id=ruleset.id,
        signal_only_mode=True,
    )
    db_session.add(run)
    db_session.flush()

    db_session.add(
        SignalCandidate(
            signal_run_id=run.id,
            symbol="AAPL",
            rank=1,
            composite_score=Decimal("0.8000"),
            valuation_score=Decimal("0.9000"),
            risk_score=Decimal("0.7000"),
            technical_score=Decimal("0.6500"),
            volatility_score=Decimal("0.8500"),
        )
    )
    db_session.commit()

    message = telegram.build_message(db_session, run)
    assert "Mini Quant Daily LEAPS Candidates" in message
    assert "No reasons captured" in message


def test_send_message_returns_false_without_credentials(db_session) -> None:
    ruleset = RulesetVersion(version="v-send", config_json="{}")
    db_session.add(ruleset)
    db_session.flush()

    run = SignalRun(
        as_of_date=date(2026, 2, 18),
        status="completed",
        top_n=5,
        ruleset_version_id=ruleset.id,
        signal_only_mode=True,
    )
    db_session.add(run)
    db_session.commit()

    assert telegram.send_message(db_session, run) is False
