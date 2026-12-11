# Backend — FastAPI Service

FastAPI REST API backed by PostgreSQL. Covers auth, item management, loans, movements, traceability, dashboard, reports, and an offline AI consumption-prediction model.

- **Runtime:** Python 3.12
- **Framework:** FastAPI 0.111 + SQLAlchemy 2.0 (async) + Alembic
- **DB driver:** asyncpg (PostgreSQL 16)
- **API docs:** http://localhost:8000/docs (Swagger UI) · http://localhost:8000/redoc

---

## Prerequisites

| Tool | Version | Check |
|------|---------|-------|
| Python | 3.12+ | `python3 --version` |
| pip | any | `pip --version` |
| PostgreSQL | 16 (or Docker) | `psql --version` |

Python 3.12 is required. The asyncpg driver and some Pydantic internals are version-sensitive.

---

## Option 1 — Run locally (no Docker)

### 1. Environment file

Copy the root `.env.example` to the project root (if not done already) and fill in your values:

```bash
# from project root
cp .env.example .env
```

The backend reads these variables at startup. At minimum, set:

```dotenv
DATABASE_URL=postgresql+asyncpg://<user>:<password>@localhost:5432/<dbname>
SECRET_KEY=<32-byte hex — generate with: python3 -c "import secrets; print(secrets.token_hex(32))">
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
FIRST_ADMIN_EMAIL=admin@sena.edu.co
FIRST_ADMIN_PASSWORD=changeme
```

`DATABASE_URL` must use the `postgresql+asyncpg://` prefix. Using `postgresql://` will raise a runtime error.

### 2. Create a virtual environment and install dependencies

```bash
# from project root — uses make
make back-install

# or manually
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Apply database migrations

```bash
# from project root
make back-migrate

# or manually (venv must be active)
cd backend
source .venv/bin/activate
export $(grep -v '^#' ../.env | xargs)
alembic upgrade head
```

The seed script runs automatically on first startup and creates the three default users (admin, almacen, instructor).

### 4. Start the development server

```bash
# from project root
make back-dev

# or manually
cd backend
source .venv/bin/activate
export $(grep -v '^#' ../.env | xargs)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server starts on **http://localhost:8000** with auto-reload. Changes to any `.py` file restart it automatically.

---

## Option 2 — Run via Docker Compose (full stack)

See the root `INSTRUCTIONS.md` for full-stack Docker instructions. To start only the backend and its database:

```bash
# from project root
docker compose up --build postgres backend
```

The backend container runs `alembic upgrade head` automatically before starting uvicorn.

---

## Environment variables reference

All variables are read from the root `.env` file via `app/core/config.py`.

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | Yes | Async connection string — must start with `postgresql+asyncpg://` |
| `SECRET_KEY` | Yes | 32-byte hex key for JWT signing |
| `ALGORITHM` | Yes | JWT algorithm (`HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Yes | Token lifetime in minutes (default: `480`) |
| `FIRST_ADMIN_EMAIL` | Yes | Seeded admin email |
| `FIRST_ADMIN_PASSWORD` | Yes | Seeded admin password |
| `FIRST_ALMACEN_EMAIL` | No | Seeded warehouse user email |
| `FIRST_ALMACEN_PASSWORD` | No | Seeded warehouse user password |
| `FIRST_INSTRUCTOR_EMAIL` | No | Seeded instructor email |
| `FIRST_INSTRUCTOR_PASSWORD` | No | Seeded instructor password |

---

## Alembic (database migrations)

After changing any SQLAlchemy model in `app/models/`, generate and apply a migration:

```bash
# inside the running Docker container
docker compose exec backend alembic revision --autogenerate -m "describe the change"
docker compose exec backend alembic upgrade head

# or locally (venv active, .env exported)
cd backend
alembic revision --autogenerate -m "describe the change"
alembic upgrade head

# roll back one step
alembic downgrade -1
```

Always review the generated file in `alembic/versions/` before committing. Never edit a migration that has already been applied to any environment.

---

## Code quality

```bash
make back-lint      # ruff check app/
make back-format    # ruff format app/
```

Both commands run inside the local venv. The `python-format-lint` hook runs them automatically on every `.py` save.

---

## Project layout

```
backend/
├── Dockerfile                   # python:3.12-slim; entrypoint: alembic upgrade head && uvicorn
├── requirements.txt             # Pinned dependencies
├── alembic.ini
├── alembic/versions/            # Auto-generated migrations — never edit manually
└── app/
    ├── main.py                  # App factory; registers routers; configures CORS
    ├── core/
    │   ├── config.py            # pydantic-settings — all config from env
    │   ├── database.py          # AsyncEngine + AsyncSessionLocal
    │   └── seed.py              # Creates default users on first startup
    ├── auth/
    │   ├── jwt.py               # create_access_token / decode_access_token
    │   └── dependencies.py      # get_current_user, require_role(*roles)
    ├── models/                  # SQLAlchemy ORM models
    ├── schemas/                 # Pydantic v2 request/response schemas
    ├── routers/                 # Thin FastAPI routers — delegate to services
    ├── services/                # Business logic + all DB transactions
    └── ml/
        ├── trainer.py           # Trains LinearRegression per item (joblib → .pkl)
        └── predictor.py         # Loads .pkl, returns prediction + confidence
```

---

## Default credentials (seed data)

| Email | Password (`.env` default) | Role |
|-------|--------------------------|------|
| admin@sena.edu.co | changeme | ADMINISTRADOR |
| almacen@sena.edu.co | changeme | ALMACEN |
| instructor@sena.edu.co | changeme | INSTRUCTOR |

Change these in `.env` before running in any shared environment.

---

## Troubleshooting

**`asyncpg` connection refused**
Postgres is not running or `DATABASE_URL` host/port is wrong. Confirm with `psql -U <user> -h localhost -p 5432`.

**`relation "items" does not exist`**
Migrations have not been applied. Run `alembic upgrade head`.

**Empty autogenerated migration**
Alembic cannot see your models. Check that `alembic/env.py` imports `app.models` and targets `Base.metadata`.

**`SECRET_KEY` warning on startup**
Still set to the placeholder value. Generate a real key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```
