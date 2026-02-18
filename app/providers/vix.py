from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from app.providers.types import VixPoint


class VixProvider:
    """Replace this stub with real VIX data source."""

    def get_snapshot(self, as_of_date: date) -> VixPoint:
        seed = hash((as_of_date.toordinal(), "vix"))
        rng = random.Random(seed)
        close = Decimal(str(round(rng.uniform(12.0, 35.0), 4)))
        regime = "stress" if close >= Decimal("24.0") else "calm"
        return VixPoint(as_of_date=as_of_date, close=close, regime=regime)
