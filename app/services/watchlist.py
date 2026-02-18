from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Watchlist

DEFAULT_WATCHLIST = [
    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "META",
    "NVDA",
    "TSLA",
    "JPM",
    "UNH",
    "XOM",
]


@dataclass(frozen=True)
class WatchlistEntry:
    symbol: str
    asset_class: str
    include_in_candidates: bool


def get_active_entries(db: Session) -> list[WatchlistEntry]:
    rows = db.scalars(select(Watchlist).where(Watchlist.is_active.is_(True))).all()
    if not rows:
        return [
            WatchlistEntry(
                symbol=symbol,
                asset_class="EQUITY",
                include_in_candidates=True,
            )
            for symbol in DEFAULT_WATCHLIST
        ]
    return [
        WatchlistEntry(
            symbol=row.symbol,
            asset_class=row.asset_class,
            include_in_candidates=row.include_in_candidates,
        )
        for row in rows
    ]


def get_active_symbols(db: Session) -> list[str]:
    return [entry.symbol for entry in get_active_entries(db)]


def get_candidate_symbols(db: Session) -> list[str]:
    return [entry.symbol for entry in get_active_entries(db) if entry.include_in_candidates]
