from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.models import RulesetVersion, SignalCandidate, SignalReason, SignalRun
from app.db.session import get_db
from app.main import app


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_and_runs_routes_with_db_override() -> None:
    engine = create_engine(
        "sqlite+pysqlite://",
        future=True,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)()

    def _override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as client:
            ready = client.get("/ready")
            assert ready.status_code == 200
            assert ready.json() == {"status": "ready"}

            latest_missing = client.get("/api/runs/latest")
            assert latest_missing.status_code == 404

            ruleset = RulesetVersion(version="v-test", config_json='{"k":"v"}')
            session.add(ruleset)
            session.flush()

            run = SignalRun(
                as_of_date=date(2026, 2, 18),
                status="completed",
                top_n=5,
                ruleset_version_id=ruleset.id,
                signal_only_mode=True,
            )
            session.add(run)
            session.flush()

            candidate = SignalCandidate(
                signal_run_id=run.id,
                symbol="AAPL",
                rank=1,
                composite_score=Decimal("0.8123"),
                valuation_score=Decimal("0.9000"),
                risk_score=Decimal("0.8000"),
                technical_score=Decimal("0.7000"),
                volatility_score=Decimal("0.8500"),
            )
            session.add(candidate)
            session.flush()

            session.add(
                SignalReason(
                    signal_candidate_id=candidate.id,
                    reason_code="VALUE_MARGIN_OF_SAFETY",
                    message="Margin of safety above threshold",
                    source="fundamental",
                )
            )
            session.commit()

            latest = client.get("/api/runs/latest")
            assert latest.status_code == 200
            payload = latest.json()
            assert payload["run_id"] == run.id
            assert payload["candidates"][0]["symbol"] == "AAPL"

            by_id = client.get(f"/api/runs/{run.id}")
            assert by_id.status_code == 200
            assert by_id.json()["run_id"] == run.id
    finally:
        app.dependency_overrides.clear()
        session.close()
        engine.dispose()
