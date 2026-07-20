# Examples FastAPI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `examples/fastapi/` — a standalone FastAPI + SQLModel CRUD template backed by MySQL (docker-compose) with pytest.

**Architecture:** Standalone uv project under `examples/fastapi/`. Sync SQLModel sessions via FastAPI `Depends`. One `Item` resource under `/items`. App DB `fastapi_demo`; tests use `fastapi_demo_test`. Tables created with `SQLModel.metadata.create_all` on startup (no Alembic).

**Tech Stack:** FastAPI, uvicorn, SQLModel, PyMySQL, python-dotenv, pytest, httpx, MySQL 8 (docker-compose)

**Spec:** `docs/superpowers/specs/2026-07-17-examples-fastapi-design.md`

## Global Constraints

- Python `>=3.11`
- Standalone project: do **not** add FastAPI deps to the repo root `pyproject.toml`
- No auth, no Alembic, no Dockerizing the app process
- Commit messages: Angular convention (`feat(examples): …`, `test(examples): …`, `docs(examples): …`)
- Do not commit `.env` (only `.env.example`)

## File map

| Path | Responsibility |
|------|----------------|
| `examples/fastapi/pyproject.toml` | uv project + deps |
| `examples/fastapi/docker-compose.yml` | MySQL 8 |
| `examples/fastapi/docker/init.sql` | create `fastapi_demo_test` |
| `examples/fastapi/.env.example` | `DATABASE_URL` / `TEST_DATABASE_URL` |
| `examples/fastapi/.gitignore` | `.env`, `.venv`, caches |
| `examples/fastapi/README.md` | runbook |
| `examples/fastapi/app/config.py` | load env URLs |
| `examples/fastapi/app/db.py` | engine, session, `get_session`, `init_db` |
| `examples/fastapi/app/models.py` | `Item` table |
| `examples/fastapi/app/schemas.py` | `ItemCreate`, `ItemUpdate` |
| `examples/fastapi/app/routers/items.py` | CRUD routes |
| `examples/fastapi/app/main.py` | app + lifespan/startup + router |
| `examples/fastapi/tests/conftest.py` | test engine/session/client, truncate |
| `examples/fastapi/tests/test_items.py` | CRUD + 404 tests |

---

### Task 1: Scaffold project + MySQL

**Files:**
- Create: `examples/fastapi/pyproject.toml`
- Create: `examples/fastapi/docker-compose.yml`
- Create: `examples/fastapi/docker/init.sql`
- Create: `examples/fastapi/.env.example`
- Create: `examples/fastapi/.gitignore`
- Create: `examples/fastapi/app/__init__.py`
- Create: `examples/fastapi/app/routers/__init__.py`
- Create: `examples/fastapi/tests/__init__.py`

**Interfaces:**
- Consumes: nothing
- Produces: runnable `uv sync`; MySQL with DBs `fastapi_demo` and `fastapi_demo_test`; env template URLs

- [ ] **Step 1: Create `pyproject.toml`**

```toml
[project]
name = "examples-fastapi"
version = "0.1.0"
description = "FastAPI + SQLModel + MySQL CRUD template"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.32",
    "sqlmodel>=0.0.22",
    "pymysql>=1.1",
    "python-dotenv>=1.0",
    "cryptography>=43",
]

[dependency-groups]
dev = [
    "pytest>=8,<9",
    "httpx>=0.27",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "-q"
```

- [ ] **Step 2: Create compose + init SQL**

`examples/fastapi/docker-compose.yml`:

```yaml
services:
  mysql:
    image: mysql:8
    ports:
      - "3306:3306"
    environment:
      MYSQL_ROOT_PASSWORD: root
      MYSQL_USER: fastapi
      MYSQL_PASSWORD: fastapi
      MYSQL_DATABASE: fastapi_demo
    volumes:
      - ./docker/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "127.0.0.1", "-uroot", "-proot"]
      interval: 5s
      timeout: 5s
      retries: 20
```

`examples/fastapi/docker/init.sql`:

```sql
CREATE DATABASE IF NOT EXISTS fastapi_demo_test;
GRANT ALL PRIVILEGES ON fastapi_demo_test.* TO 'fastapi'@'%';
FLUSH PRIVILEGES;
```

- [ ] **Step 3: Create `.env.example` and `.gitignore`**

`.env.example`:

```env
DATABASE_URL=mysql+pymysql://fastapi:fastapi@127.0.0.1:3306/fastapi_demo
TEST_DATABASE_URL=mysql+pymysql://fastapi:fastapi@127.0.0.1:3306/fastapi_demo_test
```

`.gitignore`:

```
.env
.venv/
__pycache__/
.pytest_cache/
*.pyc
```

Empty `__init__.py` files under `app/`, `app/routers/`, `tests/`.

- [ ] **Step 4: Sync deps and start MySQL**

```bash
cd examples/fastapi
cp .env.example .env
uv sync --group dev
docker compose up -d
docker compose ps
```

Expected: `uv sync` succeeds; MySQL container healthy (wait for healthcheck if needed).

- [ ] **Step 5: Commit**

```bash
git add examples/fastapi/pyproject.toml examples/fastapi/docker-compose.yml \
  examples/fastapi/docker/init.sql examples/fastapi/.env.example \
  examples/fastapi/.gitignore examples/fastapi/app/__init__.py \
  examples/fastapi/app/routers/__init__.py examples/fastapi/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(examples): scaffold fastapi project with mysql compose

EOF
)"
```

---

### Task 2: Config, DB session, Item model

**Files:**
- Create: `examples/fastapi/app/config.py`
- Create: `examples/fastapi/app/db.py`
- Create: `examples/fastapi/app/models.py`
- Create: `examples/fastapi/tests/test_db.py`

**Interfaces:**
- Consumes: `DATABASE_URL` from `.env`
- Produces:
  - `settings.database_url: str`
  - `settings.test_database_url: str`
  - `get_engine(url: str) -> Engine`
  - `get_session(engine: Engine | None = None)` → generator yielding `Session`
  - `init_db(engine: Engine) -> None`
  - `class Item(SQLModel, table=True)` with fields `id`, `title`, `description`, `created_at`

- [ ] **Step 1: Write failing test**

`examples/fastapi/tests/test_db.py`:

```python
from sqlmodel import Session, select

from app.db import get_engine, init_db
from app.models import Item
from app.config import settings


def test_init_db_creates_item_table():
    engine = get_engine(settings.test_database_url)
    init_db(engine)
    with Session(engine) as session:
        item = Item(title="hello", description="world")
        session.add(item)
        session.commit()
        session.refresh(item)
        assert item.id is not None
        rows = session.exec(select(Item)).all()
        assert len(rows) >= 1
        session.delete(item)
        session.commit()
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd examples/fastapi
uv run pytest tests/test_db.py::test_init_db_creates_item_table -v
```

Expected: FAIL (import error / module not found).

- [ ] **Step 3: Implement config, db, models**

`app/config.py`:

```python
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
import os

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class Settings(BaseModel):
    database_url: str = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://fastapi:fastapi@127.0.0.1:3306/fastapi_demo",
    )
    test_database_url: str = os.getenv(
        "TEST_DATABASE_URL",
        "mysql+pymysql://fastapi:fastapi@127.0.0.1:3306/fastapi_demo_test",
    )


settings = Settings()
```

`app/models.py`:

```python
from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


class Item(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    description: str | None = None
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
```

`app/db.py`:

```python
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.engine import Engine

from app.config import settings

_engine: Engine | None = None


def get_engine(url: str | None = None) -> Engine:
    global _engine
    if url is not None:
        return create_engine(url, pool_pre_ping=True)
    if _engine is None:
        _engine = create_engine(settings.database_url, pool_pre_ping=True)
    return _engine


def init_db(engine: Engine | None = None) -> None:
    SQLModel.metadata.create_all(engine or get_engine())


def get_session() -> Generator[Session, None, None]:
    with Session(get_engine()) as session:
        yield session
```

Note: if `pydantic` is not pulled in transitively, add `pydantic>=2` to `pyproject.toml` dependencies (FastAPI/SQLModel usually already provide it). Prefer `os.getenv` + a plain namespace object if you want zero extra import surface — but `BaseModel` above is fine when pydantic is present.

- [ ] **Step 4: Run test to verify it passes**

```bash
cd examples/fastapi
uv run pytest tests/test_db.py::test_init_db_creates_item_table -v
```

Expected: PASS (MySQL must be up).

- [ ] **Step 5: Commit**

```bash
git add examples/fastapi/app/config.py examples/fastapi/app/db.py \
  examples/fastapi/app/models.py examples/fastapi/tests/test_db.py \
  examples/fastapi/pyproject.toml
git commit -m "$(cat <<'EOF'
feat(examples): add sqlmodel item model and mysql session

EOF
)"
```

---

### Task 3: Item schemas, router CRUD, app entry

**Files:**
- Create: `examples/fastapi/app/schemas.py`
- Create: `examples/fastapi/app/routers/items.py`
- Create: `examples/fastapi/app/main.py`
- Create: `examples/fastapi/tests/conftest.py`
- Create: `examples/fastapi/tests/test_items.py`

**Interfaces:**
- Consumes: `Item`, `get_session`, `init_db`, `get_engine`, `settings`
- Produces:
  - `ItemCreate(title: str, description: str | None = None)`
  - `ItemUpdate(title: str | None = None, description: str | None = None)`
  - Routes under `/items` as in the spec
  - `app` in `app.main`

- [ ] **Step 1: Write failing API tests + conftest**

`tests/conftest.py`:

```python
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from app.config import settings
from app.db import get_session
from app.main import app
from app.models import Item


@pytest.fixture()
def engine():
    eng = create_engine(settings.test_database_url, pool_pre_ping=True)
    SQLModel.metadata.drop_all(eng)
    SQLModel.metadata.create_all(eng)
    yield eng
    SQLModel.metadata.drop_all(eng)


@pytest.fixture()
def client(engine):
    def _override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = _override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
```

`tests/test_items.py`:

```python
def test_create_item(client):
    r = client.post("/items/", json={"title": "a", "description": "b"})
    assert r.status_code == 200
    body = r.json()
    assert body["id"] is not None
    assert body["title"] == "a"
    assert body["description"] == "b"
    assert "created_at" in body


def test_list_items(client):
    client.post("/items/", json={"title": "x"})
    client.post("/items/", json={"title": "y"})
    r = client.get("/items/")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_get_item(client):
    created = client.post("/items/", json={"title": "one"}).json()
    r = client.get(f"/items/{created['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "one"


def test_get_item_404(client):
    assert client.get("/items/999999").status_code == 404


def test_patch_item(client):
    created = client.post("/items/", json={"title": "old"}).json()
    r = client.patch(f"/items/{created['id']}", json={"title": "new"})
    assert r.status_code == 200
    assert r.json()["title"] == "new"


def test_patch_item_404(client):
    assert client.patch("/items/999999", json={"title": "x"}).status_code == 404


def test_delete_item(client):
    created = client.post("/items/", json={"title": "gone"}).json()
    r = client.delete(f"/items/{created['id']}")
    assert r.status_code == 200
    assert client.get(f"/items/{created['id']}").status_code == 404


def test_delete_item_404(client):
    assert client.delete("/items/999999").status_code == 404
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd examples/fastapi
uv run pytest tests/test_items.py -v
```

Expected: FAIL (cannot import `app.main` / routes missing).

- [ ] **Step 3: Implement schemas, router, main**

`app/schemas.py`:

```python
from sqlmodel import SQLModel


class ItemCreate(SQLModel):
    title: str
    description: str | None = None


class ItemUpdate(SQLModel):
    title: str | None = None
    description: str | None = None
```

`app/routers/items.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db import get_session
from app.models import Item
from app.schemas import ItemCreate, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])


@router.post("/", response_model=Item)
def create_item(payload: ItemCreate, session: Session = Depends(get_session)) -> Item:
    item = Item.model_validate(payload)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.get("/", response_model=list[Item])
def list_items(session: Session = Depends(get_session)) -> list[Item]:
    return list(session.exec(select(Item)).all())


@router.get("/{item_id}", response_model=Item)
def get_item(item_id: int, session: Session = Depends(get_session)) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.patch("/{item_id}", response_model=Item)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    session: Session = Depends(get_session),
) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    data = payload.model_dump(exclude_unset=True)
    item.sqlmodel_update(data)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{item_id}", response_model=Item)
def delete_item(item_id: int, session: Session = Depends(get_session)) -> Item:
    item = session.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return item
```

`app/main.py`:

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import init_db
from app.routers import items


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="examples-fastapi", lifespan=lifespan)
app.include_router(items.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd examples/fastapi
uv run pytest tests/test_items.py tests/test_db.py -v
```

Expected: all PASS.

Smoke the app (optional):

```bash
uv run uvicorn app.main:app --reload
# GET http://127.0.0.1:8000/health  → {"status":"ok"}
# open http://127.0.0.1:8000/docs
```

- [ ] **Step 5: Commit**

```bash
git add examples/fastapi/app/schemas.py examples/fastapi/app/routers/items.py \
  examples/fastapi/app/main.py examples/fastapi/tests/conftest.py \
  examples/fastapi/tests/test_items.py
git commit -m "$(cat <<'EOF'
feat(examples): add item crud api and pytest coverage

EOF
)"
```

---

### Task 4: README runbook

**Files:**
- Create: `examples/fastapi/README.md`

**Interfaces:**
- Consumes: Task 1–3 deliverables
- Produces: documented run / test commands matching the spec runbook

- [ ] **Step 1: Write README**

Write `examples/fastapi/README.md` with:

- Title: `examples/fastapi`
- One-line description: FastAPI + SQLModel Item CRUD + MySQL 8 (docker-compose)
- Requirements: Python 3.11+, uv, Docker Compose
- Setup commands:

```bash
cp .env.example .env
docker compose up -d
uv sync --group dev
```

- Note: wait until MySQL is healthy (`docker compose ps`)
- Run:

```bash
uv run uvicorn app.main:app --reload
```

- Links: `/health`, `/docs`
- Test: `uv run pytest`
- Note: tests use `TEST_DATABASE_URL` (`fastapi_demo_test`), not the demo database

- [ ] **Step 2: Commit**

```bash
git add examples/fastapi/README.md
git commit -m "$(cat <<'EOF'
docs(examples): add fastapi template runbook

EOF
)"
```

---

## Plan self-review

| Spec requirement | Task |
|------------------|------|
| Standalone uv project under `examples/fastapi/` | Task 1 |
| docker-compose MySQL 8 + `fastapi_demo` | Task 1 |
| `fastapi_demo_test` for tests | Task 1 init.sql + Task 3 conftest |
| `.env.example`, no committed secrets | Task 1 |
| `config` / `db` / `models` / `schemas` / routers / `main` | Tasks 2–3 |
| Item fields + CRUD + 404 | Task 3 |
| `create_all` on startup | Task 3 lifespan |
| pytest CRUD + 404 | Task 3 |
| README runbook | Task 4 |
| No auth / Alembic / root pyproject wiring | honored (not in any task) |

No TBD placeholders. Type names consistent: `Item`, `ItemCreate`, `ItemUpdate`, `get_session`, `init_db`, `settings`.
