# Design: examples/fastapi (SQLModel + MySQL)

**Date:** 2026-07-17  
**Status:** approved (pending implementation)

## Goal

Add a small, extensible FastAPI template under `examples/fastapi/` with:

- Split routers
- Simple Item CRUD
- MySQL via docker-compose
- pytest coverage for the CRUD API

## Non-goals

- Auth / JWT
- Alembic migrations (use `create_all` for the template)
- Dockerizing the FastAPI app itself
- Wiring this example into the root `pyproject.toml`

## Stack

| Piece | Choice |
|-------|--------|
| Framework | FastAPI + uvicorn |
| ORM / models | SQLModel (SQLAlchemy underneath) |
| DB driver | PyMySQL |
| Config | `python-dotenv` + env vars |
| Tests | pytest + httpx `TestClient` |
| MySQL | `mysql:8` via docker-compose |

## Layout

```
examples/fastapi/
  docker-compose.yml
  pyproject.toml          # standalone uv project
  .env.example
  README.md
  app/
    __init__.py
    main.py               # FastAPI app + include_router
    config.py             # DATABASE_URL from env
    db.py                 # engine, Session, get_session
    models.py             # Item table model
    schemas.py            # ItemCreate, ItemUpdate only; responses use Item
    routers/
      __init__.py
      items.py
  tests/
    conftest.py
    test_items.py
```

## Data model

**Item**

| Field | Type | Notes |
|-------|------|--------|
| id | int | primary key |
| title | str | required |
| description | str \| None | optional |
| created_at | datetime | set on create |

## API

Prefix: `/items`

| Method | Path | Behavior |
|--------|------|----------|
| POST | `/` | create item |
| GET | `/` | list items |
| GET | `/{id}` | get one; 404 if missing |
| PATCH | `/{id}` | partial update; 404 if missing |
| DELETE | `/{id}` | delete; 404 if missing |

Startup: call `SQLModel.metadata.create_all` so tables exist without Alembic.

## MySQL / config

- `docker-compose.yml` runs MySQL 8, database `fastapi_demo`, host port `3306`.
- Credentials and `DATABASE_URL` documented in `.env.example` (copy to `.env` locally; do not commit secrets).
- Example URL shape: `mysql+pymysql://user:pass@127.0.0.1:3306/fastapi_demo`

## Tests

- Require MySQL (compose) to be up.
- Use a dedicated database `fastapi_demo_test` (created in compose init or fixture) so tests never touch `fastapi_demo`.
- Cover create, list, get, update, delete, and 404 paths with `TestClient`.
- Each test function truncates `Item` (or drops/recreates tables) so order does not matter.

## Runbook (target)

```bash
cd examples/fastapi
cp .env.example .env
docker compose up -d
uv sync
uv run uvicorn app.main:app --reload
uv run pytest
```

## Deferred (add when needed)

- Alembic when schema changes must be non-destructive
- Auth when the template is used behind a real API boundary
- Async engine / asyncmy if sync sessions become a bottleneck
