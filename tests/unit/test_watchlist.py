from app.db.models import Watchlist
from app.services.watchlist import get_active_symbols, get_candidate_symbols


def test_watchlist_candidate_filter(db_session) -> None:
    db_session.add_all(
        [
            Watchlist(symbol="AAPL", asset_class="EQUITY", is_active=True, include_in_candidates=True),
            Watchlist(symbol="EURGBP", asset_class="FX", is_active=True, include_in_candidates=False),
            Watchlist(symbol="BTCUSD", asset_class="CRYPTO", is_active=True, include_in_candidates=False),
        ]
    )
    db_session.commit()

    all_symbols = get_active_symbols(db_session)
    candidate_symbols = get_candidate_symbols(db_session)

    assert "AAPL" in all_symbols
    assert "EURGBP" in all_symbols
    assert "BTCUSD" in all_symbols
    assert candidate_symbols == ["AAPL"]
