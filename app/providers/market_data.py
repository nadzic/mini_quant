from __future__ import annotations

import random
from datetime import date
from decimal import Decimal

from app.providers.types import OhlcvPoint


class MarketDataProvider:
    """Replace this stub with a real provider implementation."""

    def get_daily_ohlcv(self, symbol: str, as_of_date: date) -> OhlcvPoint:
        seed = hash((symbol, as_of_date.toordinal(), "ohlcv"))
        rng = random.Random(seed)

        close = Decimal(str(round(rng.uniform(20, 350), 2)))
        spread = Decimal(str(round(rng.uniform(0.5, 4.0), 2)))
        open_price = close - Decimal(str(round(rng.uniform(-1.2, 1.2), 2)))
        high = close + spread
        low = close - spread
        volume = int(rng.uniform(1_000_000, 20_000_000))
        return OhlcvPoint(
            symbol=symbol,
            as_of_date=as_of_date,
            open=open_price,
            high=high,
            low=low,
            close=close,
            volume=volume,
        )
