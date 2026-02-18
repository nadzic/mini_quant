from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Watchlist(Base):
    __tablename__ = "watchlist"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    asset_class: Mapped[str] = mapped_column(String(24), default="EQUITY")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    include_in_candidates: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RulesetVersion(Base):
    __tablename__ = "ruleset_version"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    config_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class MarketSnapshot(Base):
    __tablename__ = "market_snapshot"
    __table_args__ = (UniqueConstraint("symbol", "as_of_date", name="uq_market_symbol_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    open: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    high: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    low: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    close: Mapped[Decimal] = mapped_column(Numeric(14, 4))
    volume: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class FundamentalSnapshot(Base):
    __tablename__ = "fundamental_snapshot"
    __table_args__ = (UniqueConstraint("symbol", "as_of_date", name="uq_fund_symbol_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    fair_value_gap_pct: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    net_debt_to_ebitda: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    interest_coverage: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    fcf_positive: Mapped[bool] = mapped_column(Boolean)
    dilution_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    earnings_volatility_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    style_risk_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class OptionsSnapshot(Base):
    __tablename__ = "options_snapshot"
    __table_args__ = (UniqueConstraint("symbol", "as_of_date", name="uq_options_symbol_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    iv: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    iv_rank: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    iv_percentile: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    suggested_expiry_months: Mapped[int] = mapped_column(Integer, default=12)
    target_delta: Mapped[Decimal] = mapped_column(Numeric(8, 4), default=Decimal("0.70"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class VixSnapshot(Base):
    __tablename__ = "vix_snapshot"
    __table_args__ = (UniqueConstraint("as_of_date", name="uq_vix_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    close: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    regime: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SignalRun(Base):
    __tablename__ = "signal_run"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    as_of_date: Mapped[date] = mapped_column(Date, index=True)
    status: Mapped[str] = mapped_column(String(32), default="started")
    top_n: Mapped[int] = mapped_column(Integer, default=5)
    ruleset_version_id: Mapped[int] = mapped_column(ForeignKey("ruleset_version.id"), index=True)
    signal_only_mode: Mapped[bool] = mapped_column(Boolean, default=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    ruleset: Mapped[RulesetVersion] = relationship()
    candidates: Mapped[list[SignalCandidate]] = relationship(back_populates="run")


class SignalCandidate(Base):
    __tablename__ = "signal_candidate"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    signal_run_id: Mapped[int] = mapped_column(ForeignKey("signal_run.id"), index=True)
    symbol: Mapped[str] = mapped_column(String(16), index=True)
    rank: Mapped[int] = mapped_column(Integer)
    composite_score: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    valuation_score: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    risk_score: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    technical_score: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    volatility_score: Mapped[Decimal] = mapped_column(Numeric(8, 4))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    run: Mapped[SignalRun] = relationship(back_populates="candidates")
    reasons: Mapped[list[SignalReason]] = relationship(back_populates="candidate")


class SignalReason(Base):
    __tablename__ = "signal_reason"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    signal_candidate_id: Mapped[int] = mapped_column(ForeignKey("signal_candidate.id"), index=True)
    reason_code: Mapped[str] = mapped_column(String(64), index=True)
    message: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    candidate: Mapped[SignalCandidate] = relationship(back_populates="reasons")
