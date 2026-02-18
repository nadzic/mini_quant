<p align="center">
  <img src="./mini_quant_logo.svg" alt="Mini Quant logo" width="720" />
</p>

# mini_quant

**Signal-only daily LEAPS candidate screener with explainable scoring, run history, and API access.**

<p align="center">
  <a href="#"><img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white"></a>
  <a href="#"><img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white"></a>
  <a href="#"><img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white"></a>
  <a href="#"><img alt="Celery" src="https://img.shields.io/badge/Celery-5.4%2B-37814A?logo=celery&logoColor=white"></a>
  <a href="#"><img alt="Redis" src="https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white"></a>
</p>

---

## Features

- Daily scheduled screening pipeline (Celery Beat + Worker)
- Mixed-asset watchlist support (equity, FX, crypto, commodities, indices)
- Snapshot ingestion for market, fundamentals, options context, and VIX regime
- Fundamental + technical + options-context filters with explainable outcomes
- Composite scoring and Top-N ranking for LEAPS candidates
- Persistent run history with candidate-level reasons exposed via API
- Signal-only safety guard (`SIGNAL_ONLY_MODE=true`) to avoid trade execution

## Quick Start (Docker)

```bash
# 1) Create env file
cp .env.example .env

# 2) Start API + worker + beat + postgres + redis
docker compose up --build -d

# 3) Apply migrations
docker compose exec api alembic upgrade head

# 4) Trigger one run manually
docker compose exec api python -m app.tasks.daily_pipeline

# 5) Inspect latest result
curl http://localhost:8000/api/runs/latest
```

## Configuration

Set values in `.env`:

```env
APP_ENV=local
APP_NAME=mini-quant
API_HOST=0.0.0.0
API_PORT=8000

POSTGRES_USER=mini_quant
POSTGRES_PASSWORD=mini_quant
POSTGRES_DB=mini_quant
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

SIGNAL_ONLY_MODE=true
RUN_SCHEDULE_CRON=0 20 * * 1-5
DEFAULT_TOP_N=5

TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

## Pipeline Overview

`Scheduler -> Ingestion -> Snapshot Storage -> Screening Filters -> Scoring -> Signal Run Persistence -> API/Notification`

Core modules:

- `app/tasks/ingestion.py` - daily market/fundamental/options/VIX snapshot upserts
- `app/services/pipeline.py` - screening, scoring, ranking, and run persistence
- `app/tasks/daily_pipeline.py` - orchestration task for ingest + score + notify
- `app/api/routes/runs.py` - run inspection endpoints
- `app/notifications/telegram.py` - message formatting and notification integration point

## API

Base URL: `http://localhost:8000`

- `GET /health`
- `GET /ready`
- `GET /api/runs/latest`
- `GET /api/runs/{run_id}`

Example:

```bash
curl http://localhost:8000/api/runs/latest | python -m json.tool
```

## Development (No Docker)

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# Install package + dev dependencies
pip install --use-feature=in-tree-build ".[dev]"

# Run tests
PYTHONPATH="$PWD" pytest
```

## Safety and Governance

- Signal-only execution guard enforced by `run_pipeline()`
- Ruleset versions are stamped on each run (`ruleset_version`)
- Candidate outputs store score components and per-rule explanations
- `watchlist.include_in_candidates` lets symbols stay active without entering ranking
- Backtest and promotion utilities are available under `app/backtest/` and `app/safety/`

## Project Structure

```text
mini_quant/
|- app/
|  |- api/
|  |- backtest/
|  |- config/
|  |- db/
|  |- notifications/
|  |- providers/
|  |- safety/
|  |- scoring/
|  |- screening/
|  |- services/
|  |- tasks/
|  `- main.py
|- alembic/
|- tests/
|- docker-compose.yml
|- pyproject.toml
`- README.md
```
