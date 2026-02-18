from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from app.providers.types import OptionsPoint


class OptionsProvider:
    """Replace this stub with options chain/IV provider calls."""

    def get_snapshot(self, symbol: str, as_of_date: date) -> OptionsPoint:
        seed = hash((symbol, as_of_date.toordinal(), "options"))
        rng = random.Random(seed)
        return OptionsPoint(
            symbol=symbol,
            as_of_date=as_of_date,
            iv=Decimal(str(round(rng.uniform(0.18, 0.80), 4))),
            iv_rank=Decimal(str(round(rng.uniform(0.0, 1.0), 4))),
            iv_percentile=Decimal(str(round(rng.uniform(0.0, 1.0), 4))),
            suggested_expiry_months=14,
            target_delta=Decimal("0.70"),
        )
