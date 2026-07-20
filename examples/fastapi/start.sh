#!/usr/bin/env bash
# Start MySQL (compose) then uvicorn with reload.
set -euo pipefail
cd "$(dirname "$0")"

[[ -f .env ]] || cp .env.example .env

docker compose up -d
echo "Waiting for MySQL..."
for _ in $(seq 1 60); do
  if docker compose exec -T mysql mysqladmin ping -h 127.0.0.1 -uroot -proot --silent 2>/dev/null; then
    break
  fi
  sleep 2
done

uv sync --group dev
exec uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
