# Mini Quant

Signal-only daily LEAPS candidate screener.

## Stack

- Python 3.9+
- FastAPI
- PostgreSQL
- Celery + Redis
- Docker Compose

## What It Does

- Runs daily screening for a 50-100 ticker watchlist
- Supports mixed watchlists (equities, FX, crypto, commodities, indices)
- Ingests market, fundamentals, options-IV context, and VIX regime snapshots
- Applies fundamental, technical, and options-context filters
- Produces explainable composite scores and ranks Top N candidates
- Sends a daily Telegram-formatted signal report (signal-only mode)

## Architecture

`Scheduler -> Data Ingestion -> Snapshot Storage -> Rule Filters -> Scoring -> Signal Report -> Telegram`

Core modules:

- `app/tasks/ingestion.py` for snapshot ingestion
- `app/services/pipeline.py` for screening/scoring/persistence
- `app/tasks/daily_pipeline.py` for scheduled orchestration
- `app/api/routes/runs.py` for run inspection endpoints

## Local Setup

1. Copy env file:
   - `cp .env.example .env`
2. Start services:
   - `docker compose up --build -d`
3. Apply migrations:
   - `docker compose exec api alembic upgrade head`
4. Trigger daily pipeline manually:
   - `docker compose exec api python -m app.tasks.daily_pipeline`
5. Check latest run:
   - `curl http://localhost:8000/api/runs/latest`

## Development (without Docker)

1. Create virtual environment:
   - `python -m venv .venv`
2. Install dependencies:
   - `.venv/bin/pip install --use-feature=in-tree-build ".[dev]"`
3. Run tests:
   - `PYTHONPATH="$PWD" .venv/bin/pytest`

## Safety

- Signal-only mode is enforced by `SIGNAL_ONLY_MODE=true`
- Every run stores:
  - ruleset version
  - snapshot references
  - explainable reasons per candidate
- Rules are versioned and stamped per run (`ruleset_version`)
- Backtest/forward-test harness and promotion gate are included under `app/backtest/` and `app/safety/`
- `watchlist.include_in_candidates` controls whether a symbol is scored as a LEAPS candidate while still staying in the active watchlist

## API Endpoints

- `GET /health`
- `GET /ready`
- `GET /api/runs/latest`
- `GET /api/runs/{run_id}`
