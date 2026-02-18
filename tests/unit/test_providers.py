from datetime import date
from decimal import Decimal

from app.providers.fundamentals import FundamentalsProvider
from app.providers.market_data import MarketDataProvider
from app.providers.options import OptionsProvider
from app.providers.vix import VixProvider


def test_market_data_provider_is_deterministic_per_symbol_and_date() -> None:
    provider = MarketDataProvider()
    as_of_date = date(2026, 2, 18)

    point_a = provider.get_daily_ohlcv("AAPL", as_of_date)
    point_b = provider.get_daily_ohlcv("AAPL", as_of_date)

    assert point_a == point_b
    assert point_a.high >= point_a.low
    assert isinstance(point_a.close, Decimal)


def test_fundamentals_provider_is_deterministic() -> None:
    provider = FundamentalsProvider()
    as_of_date = date(2026, 2, 18)

    snap_a = provider.get_snapshot("MSFT", as_of_date)
    snap_b = provider.get_snapshot("MSFT", as_of_date)

    assert snap_a == snap_b
    assert Decimal("0.0") <= snap_a.fair_value_gap_pct <= Decimal("1.0")


def test_options_provider_returns_target_defaults() -> None:
    provider = OptionsProvider()
    snapshot = provider.get_snapshot("NVDA", date(2026, 2, 18))

    assert snapshot.suggested_expiry_months == 14
    assert snapshot.target_delta == Decimal("0.70")
    assert Decimal("0.0") <= snapshot.iv_rank <= Decimal("1.0")


def test_vix_provider_regime_matches_close_level() -> None:
    provider = VixProvider()
    snapshot = provider.get_snapshot(date(2026, 2, 18))

    expected_regime = "stress" if snapshot.close >= Decimal("24.0") else "calm"
    assert snapshot.regime == expected_regime
