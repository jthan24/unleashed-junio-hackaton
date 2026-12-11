# Running the Application

This document covers three ways to run the system:

1. **Docker Compose** — recommended, runs everything with one command
2. **Backend locally** — FastAPI + PostgreSQL without Docker
3. **Frontend locally** — Vite dev server without Docker

---

## Prerequisites

| Tool | Minimum version | Check |
|------|----------------|-------|
| Docker | 24 | `docker --version` |
| Docker Compose | 2.x (plugin) | `docker compose version` |
| Python | 3.12 | `python3 --version` |
| Node.js | 20 | `node --version` |
| npm | 9 | `npm --version` |
| make | any | `make --version` |

Python and Node are only needed for local development runs. Docker is sufficient for the full stack.

---

## Option 1 — Docker Compose (recommended)

This runs PostgreSQL, the FastAPI backend, and the Vue frontend as three containers.

### Step 1 — Set up environment

```bash
make setup
```

This copies `.env.example` to `.env` and generates a random `SECRET_KEY`. Then open `.env` and set your passwords:

```bash
# Minimum values to change
POSTGRES_PASSWORD=your_secure_password
FIRST_ADMIN_PASSWORD=your_admin_password
FIRST_ALMACEN_PASSWORD=your_almacen_password
FIRST_INSTRUCTOR_PASSWORD=your_instructor_password
```

Also update `DATABASE_URL` to match your `POSTGRES_PASSWORD`:

```
DATABASE_URL=postgresql+asyncpg://inventory_user:your_secure_password@postgres:5432/inventory_db
```

### Step 2 — Build and start

```bash
make up
```

The first run builds the Docker images. Subsequent runs reuse the cache and start in seconds.

### Step 3 — Run database migrations (first time only)

```bash
make migrate
```

This generates the initial schema migration and applies it. The backend seed script creates three default users automatically on first startup.

### Step 4 — Open the app

| URL | Description |
|-----|-------------|
| http://localhost:5173 | Frontend (Vue SPA) |
| http://localhost:8000/docs | Backend API docs (Swagger UI) |
| http://localhost:8000/redoc | Backend API docs (ReDoc) |

### Default login credentials

| Email | Password (default) | Role |
|-------|-------------------|------|
| admin@sena.edu.co | changeme | ADMINISTRADOR |
| almacen@sena.edu.co | changeme | ALMACEN |
| instructor@sena.edu.co | changeme | INSTRUCTOR |

> Change these in `.env` before running in any shared environment.

### Common Docker commands

```bash
make logs          # follow logs from all services
make logs-back     # backend logs only
make logs-front    # frontend logs only
make status        # show container status
make restart       # stop and restart all services
make down          # stop containers (data is preserved)
make shell-back    # open a shell inside the backend container
make nuke          # stop containers AND delete all database data (destructive)
```

---

## Option 2 — Backend locally

Use this when you want to run FastAPI directly on your machine, connecting to either a local or Dockerised PostgreSQL.

### Step 1 — Set up environment

```bash
make setup        # creates .env if it doesn't exist
```

For a local PostgreSQL, change `DATABASE_URL` in `.env`:

```
DATABASE_URL=postgresql+asyncpg://your_user:your_password@localhost:5432/inventory_db
```

### Step 2 — Install Python dependencies

```bash
make back-install
```

This creates a virtual environment at `backend/.venv` and installs all packages from `backend/requirements.txt`.

### Step 3 — Run database migrations

```bash
make back-migrate
```

### Step 4 — Start the dev server

```bash
make back-dev
```

FastAPI starts on **http://localhost:8000** with auto-reload. API docs are at http://localhost:8000/docs.

### Other backend commands

```bash
make back-lint     # run ruff check on all backend source files
make back-format   # run ruff format on all backend source files
```

### Manual commands (without make)

```bash
cd backend

# Activate venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Generate a migration after changing a model
alembic revision --autogenerate -m "describe the change"

# Apply migrations
alembic upgrade head

# Downgrade one step
alembic downgrade -1
```

---

## Option 3 — Frontend locally

Use this when you want to run the Vite dev server directly, with hot module replacement.

### Step 1 — Configure the API URL

Create `frontend/.env.local` (this file is gitignored):

```
VITE_API_BASE_URL=http://localhost:8000
```

This tells Axios where to find the backend. If the backend is running in Docker, use `http://localhost:8000`. If both are local, same value.

### Step 2 — Install Node dependencies

```bash
make front-install
```

This runs `npm ci` inside `frontend/`.

### Step 3 — Start the dev server

```bash
make front-dev
```

Vite starts on **http://localhost:5173** with hot module replacement.

### Build for production

```bash
make front-build      # outputs to frontend/dist/
make front-preview    # preview the production build on :4173
```

### Manual commands (without make)

```bash
cd frontend

npm ci               # install dependencies
npm run dev          # dev server on :5173
npm run build        # production build → dist/
npm run preview      # preview dist/ on :4173
```

---

## Running frontend + backend locally (no Docker)

You need a running PostgreSQL instance. The simplest way is to start only the database in Docker:

```bash
docker compose up postgres -d
```

Then run backend and frontend locally in separate terminals:

```bash
# Terminal 1
make back-dev

# Terminal 2
make front-dev
```

---

## Environment variables reference

All variables live in `.env` at the project root. Never commit this file.

| Variable | Used by | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | Docker, backend | PostgreSQL username |
| `POSTGRES_PASSWORD` | Docker, backend | PostgreSQL password |
| `POSTGRES_DB` | Docker, backend | Database name |
| `DATABASE_URL` | Backend | Full async connection string (`postgresql+asyncpg://...`) |
| `SECRET_KEY` | Backend | 32-byte hex key for JWT signing |
| `ALGORITHM` | Backend | JWT algorithm (default: `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Backend | Token lifetime in minutes (default: `480`) |
| `FIRST_ADMIN_EMAIL` | Backend seed | Admin user email |
| `FIRST_ADMIN_PASSWORD` | Backend seed | Admin user password |
| `FIRST_ALMACEN_EMAIL` | Backend seed | Warehouse user email |
| `FIRST_ALMACEN_PASSWORD` | Backend seed | Warehouse user password |
| `FIRST_INSTRUCTOR_EMAIL` | Backend seed | Instructor user email |
| `FIRST_INSTRUCTOR_PASSWORD` | Backend seed | Instructor user password |
| `VITE_API_BASE_URL` | Frontend build | Backend base URL seen by the browser |

---

## Troubleshooting

**`make up` fails with "port already in use"**  
Another process is using port 8000 or 5173. Stop it or change the port mapping in `docker-compose.yml`.

**Backend exits immediately on startup**  
Run `make logs-back` to see the error. The most common causes are a wrong `DATABASE_URL` or the database not being ready yet. The healthcheck retries 10 times — if Postgres takes longer than 50 seconds, increase `retries` in `docker-compose.yml`.

**"relation does not exist" errors**  
Migrations have not been applied. Run `make migrate-apply`.

**"alembic revision --autogenerate" produces an empty migration**  
Alembic could not detect your models. Check that `alembic/env.py` imports `app.models` and that `Base.metadata` is the target.

**Frontend shows a blank page or 401 errors**  
Check that `VITE_API_BASE_URL` points to the running backend and that you are logged in. Clear `localStorage` and try again.

**Secret key warning on startup**  
If `SECRET_KEY` is still set to `replace_with_32_byte_random_hex`, run `make setup` again or generate one manually:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```
