from datetime import date
from decimal import Decimal

from app.db.models import FundamentalSnapshot
from app.screening.fundamental_filters import evaluate_fundamental_filters


def test_fundamental_filters_produce_reasoned_outcomes() -> None:
    snapshot = FundamentalSnapshot(
        symbol="AAPL",
        as_of_date=date(2026, 2, 18),
        fair_value_gap_pct=Decimal("0.32"),
        net_debt_to_ebitda=Decimal("1.8"),
        interest_coverage=Decimal("6.1"),
        fcf_positive=True,
        dilution_flag=False,
        earnings_volatility_flag=False,
        style_risk_flag=False,
    )

    outcomes = evaluate_fundamental_filters(snapshot)
    assert len(outcomes) >= 6
    assert any(o.reason_code == "VALUE_MARGIN_OF_SAFETY" and o.passed for o in outcomes)
