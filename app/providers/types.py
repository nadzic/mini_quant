from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class OhlcvPoint:
    symbol: str
    as_of_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int


@dataclass(frozen=True)
class FundamentalPoint:
    symbol: str
    as_of_date: date
    fair_value_gap_pct: Decimal
    net_debt_to_ebitda: Decimal
    interest_coverage: Decimal
    fcf_positive: bool
    dilution_flag: bool
    earnings_volatility_flag: bool
    style_risk_flag: bool


@dataclass(frozen=True)
class OptionsPoint:
    symbol: str
    as_of_date: date
    iv: Decimal
    iv_rank: Decimal
    iv_percentile: Decimal
    suggested_expiry_months: int
    target_delta: Decimal


@dataclass(frozen=True)
class VixPoint:
    as_of_date: date
    close: Decimal
    regime: str
