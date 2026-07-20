# examples/fastapi

FastAPI + SQLModel Item CRUD template with MySQL 8 (docker-compose).

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- Docker / Docker Compose

## Setup

```bash
cp .env.example .env
docker compose up -d
uv sync --group dev
```

Wait until MySQL is healthy (`docker compose ps`). Host port is **3307** (see `.env.example`).

## Run

```bash
./start.sh
```

Or manually: `uv run uvicorn app.main:app --reload`

Or all-in Docker (app + MySQL):

```bash
docker compose up --build
```

- Health: http://127.0.0.1:8000/health
- Docs: http://127.0.0.1:8000/docs

## Test

```bash
uv run pytest
```

Tests use `TEST_DATABASE_URL` (`fastapi_demo_test` on port 3307), not the demo database.
