from datetime import date, timedelta
from decimal import Decimal

from app.db.models import FundamentalSnapshot, MarketSnapshot, OptionsSnapshot, VixSnapshot, Watchlist
from app.notifications.telegram import build_message
from app.services.pipeline import run_pipeline


def _seed_history(db_session, symbol: str, as_of_date: date) -> None:
    for i in range(40):
        day = as_of_date - timedelta(days=(39 - i))
        db_session.add(
            MarketSnapshot(
                symbol=symbol,
                as_of_date=day,
                open=Decimal("99.0") + Decimal(i) * Decimal("0.1"),
                high=Decimal("101.0") + Decimal(i) * Decimal("0.1"),
                low=Decimal("98.0") + Decimal(i) * Decimal("0.1"),
                close=Decimal("100.0") + Decimal(i) * Decimal("0.1"),
                volume=1_000_000 + i * 1000,
            )
        )


def test_pipeline_creates_run_and_telegram_payload(db_session) -> None:
    as_of_date = date(2026, 2, 18)
    db_session.add(Watchlist(symbol="AAPL", is_active=True))
    _seed_history(db_session, "AAPL", as_of_date)
    db_session.add(
        FundamentalSnapshot(
            symbol="AAPL",
            as_of_date=as_of_date,
            fair_value_gap_pct=Decimal("0.30"),
            net_debt_to_ebitda=Decimal("1.5"),
            interest_coverage=Decimal("4.5"),
            fcf_positive=True,
            dilution_flag=False,
            earnings_volatility_flag=False,
            style_risk_flag=False,
        )
    )
    db_session.add(
        OptionsSnapshot(
            symbol="AAPL",
            as_of_date=as_of_date,
            iv=Decimal("0.32"),
            iv_rank=Decimal("0.40"),
            iv_percentile=Decimal("0.35"),
            suggested_expiry_months=14,
            target_delta=Decimal("0.70"),
        )
    )
    db_session.add(VixSnapshot(as_of_date=as_of_date, close=Decimal("18.0"), regime="calm"))
    db_session.commit()

    run = run_pipeline(db_session, as_of_date=as_of_date, top_n=5)
    db_session.commit()
    payload = build_message(db_session, run)

    assert run.id is not None
    assert "Mini Quant Daily LEAPS Candidates" in payload
    assert "AAPL" in payload
