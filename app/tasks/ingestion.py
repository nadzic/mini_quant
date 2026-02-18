from __future__ import annotations

from datetime import date

from celery.utils.log import get_task_logger
from sqlalchemy.dialects.postgresql import insert

from app.db.models import FundamentalSnapshot, MarketSnapshot, OptionsSnapshot, VixSnapshot
from app.db.session import SessionLocal
from app.providers.fundamentals import FundamentalsProvider
from app.providers.market_data import MarketDataProvider
from app.providers.options import OptionsProvider
from app.providers.vix import VixProvider
from app.services.watchlist import get_active_symbols
from app.tasks.celery_app import celery_app

logger = get_task_logger(__name__)


def _upsert_market(db, row: MarketSnapshot) -> None:
    stmt = insert(MarketSnapshot).values(
        symbol=row.symbol,
        as_of_date=row.as_of_date,
        open=row.open,
        high=row.high,
        low=row.low,
        close=row.close,
        volume=row.volume,
        created_at=row.created_at,
    )
    stmt = stmt.on_conflict_do_update(
        constraint="uq_market_symbol_date",
        set_={
            "open": stmt.excluded.open,
            "high": stmt.excluded.high,
            "low": stmt.excluded.low,
            "close": stmt.excluded.close,
            "volume": stmt.excluded.volume,
        },
    )
    db.execute(stmt)


def _upsert_fundamental(db, row: FundamentalSnapshot) -> None:
    stmt = insert(FundamentalSnapshot).values(
        symbol=row.symbol,
        as_of_date=row.as_of_date,
        fair_value_gap_pct=row.fair_value_gap_pct,
        net_debt_to_ebitda=row.net_debt_to_ebitda,
        interest_coverage=row.interest_coverage,
        fcf_positive=row.fcf_positive,
        dilution_flag=row.dilution_flag,
        earnings_volatility_flag=row.earnings_volatility_flag,
        style_risk_flag=row.style_risk_flag,
        created_at=row.created_at,
    )
    stmt = stmt.on_conflict_do_update(
        constraint="uq_fund_symbol_date",
        set_={
            "fair_value_gap_pct": stmt.excluded.fair_value_gap_pct,
            "net_debt_to_ebitda": stmt.excluded.net_debt_to_ebitda,
            "interest_coverage": stmt.excluded.interest_coverage,
            "fcf_positive": stmt.excluded.fcf_positive,
            "dilution_flag": stmt.excluded.dilution_flag,
            "earnings_volatility_flag": stmt.excluded.earnings_volatility_flag,
            "style_risk_flag": stmt.excluded.style_risk_flag,
        },
    )
    db.execute(stmt)


def _upsert_options(db, row: OptionsSnapshot) -> None:
    stmt = insert(OptionsSnapshot).values(
        symbol=row.symbol,
        as_of_date=row.as_of_date,
        iv=row.iv,
        iv_rank=row.iv_rank,
        iv_percentile=row.iv_percentile,
        suggested_expiry_months=row.suggested_expiry_months,
        target_delta=row.target_delta,
        created_at=row.created_at,
    )
    stmt = stmt.on_conflict_do_update(
        constraint="uq_options_symbol_date",
        set_={
            "iv": stmt.excluded.iv,
            "iv_rank": stmt.excluded.iv_rank,
            "iv_percentile": stmt.excluded.iv_percentile,
            "suggested_expiry_months": stmt.excluded.suggested_expiry_months,
            "target_delta": stmt.excluded.target_delta,
        },
    )
    db.execute(stmt)


def _upsert_vix(db, row: VixSnapshot) -> None:
    stmt = insert(VixSnapshot).values(
        as_of_date=row.as_of_date,
        close=row.close,
        regime=row.regime,
        created_at=row.created_at,
    )
    stmt = stmt.on_conflict_do_update(
        constraint="uq_vix_date",
        set_={"close": stmt.excluded.close, "regime": stmt.excluded.regime},
    )
    db.execute(stmt)


@celery_app.task(name="app.tasks.ingestion.ingest_daily_snapshots_task", autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def ingest_daily_snapshots_task(as_of_date_iso: str | None = None) -> dict[str, int | str]:
    as_of_date = date.fromisoformat(as_of_date_iso) if as_of_date_iso else date.today()
    market_provider = MarketDataProvider()
    fundamentals_provider = FundamentalsProvider()
    options_provider = OptionsProvider()
    vix_provider = VixProvider()

    db = SessionLocal()
    try:
        symbols = get_active_symbols(db)
        for symbol in symbols:
            ohlcv = market_provider.get_daily_ohlcv(symbol=symbol, as_of_date=as_of_date)
            _upsert_market(db, MarketSnapshot(**ohlcv.__dict__))

            fund = fundamentals_provider.get_snapshot(symbol=symbol, as_of_date=as_of_date)
            _upsert_fundamental(db, FundamentalSnapshot(**fund.__dict__))

            opt = options_provider.get_snapshot(symbol=symbol, as_of_date=as_of_date)
            _upsert_options(db, OptionsSnapshot(**opt.__dict__))

        vix = vix_provider.get_snapshot(as_of_date=as_of_date)
        _upsert_vix(db, VixSnapshot(**vix.__dict__))

        db.commit()
        logger.info("Ingestion completed for %s", as_of_date.isoformat())
        return {"as_of_date": as_of_date.isoformat(), "symbols": len(symbols)}
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
