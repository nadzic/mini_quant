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


def get_active_symbols(db: Session) -> list[str]:
    symbols = db.scalars(select(Watchlist.symbol).where(Watchlist.is_active.is_(True))).all()
    return list(symbols) if symbols else DEFAULT_WATCHLIST.copy()
