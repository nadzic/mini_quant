#!/usr/bin/env bash
set -euo pipefail

if [[ ! -f ".env" ]]; then
  cp .env.example .env
fi

docker compose up -d postgres redis
sleep 3
docker compose run --rm api alembic upgrade head
docker compose up -d api worker beat

echo "Mini Quant bootstrap completed."
