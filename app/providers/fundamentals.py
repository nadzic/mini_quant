from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from app.providers.types import FundamentalPoint


class FundamentalsProvider:
    """Replace this stub with provider API calls."""

    def get_snapshot(self, symbol: str, as_of_date: date) -> FundamentalPoint:
        seed = hash((symbol, as_of_date.toordinal(), "fundamentals"))
        rng = random.Random(seed)
        return FundamentalPoint(
            symbol=symbol,
            as_of_date=as_of_date,
            fair_value_gap_pct=Decimal(str(round(rng.uniform(0.05, 0.55), 4))),
            net_debt_to_ebitda=Decimal(str(round(rng.uniform(0.2, 3.2), 4))),
            interest_coverage=Decimal(str(round(rng.uniform(1.2, 12.0), 4))),
            fcf_positive=rng.choice([True, True, True, False]),
            dilution_flag=rng.choice([False, False, False, True]),
            earnings_volatility_flag=rng.choice([False, False, True]),
            style_risk_flag=rng.choice([False, False, False, True]),
        )
