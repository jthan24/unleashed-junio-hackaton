# Makefile Reference

A `Makefile` at the project root provides all commands needed to build, run, and maintain the application. Run `make help` to list every target.

## Quick start (Docker)

```bash
make setup    # create .env and generate SECRET_KEY (run once)
make up       # build images and start all services
make migrate  # generate and apply migrations (run once on a fresh database)
```

## Target Reference

### Docker targets

| Target | What it does |
|--------|-------------|
| `make setup` | Copies `.env.example` → `.env` and generates a random `SECRET_KEY`. Run once before `make up`. |
| `make up` | Builds Docker images and starts all three services (`postgres`, `backend`, `frontend`) in detached mode. |
| `make down` | Stops and removes containers. Database data is preserved in the named volume. |
| `make restart` | Runs `down` then `up`. |
| `make logs` | Follows logs from all services. |
| `make logs-back` | Follows backend logs only. |
| `make logs-front` | Follows frontend logs only. |
| `make migrate` | Runs `alembic revision --autogenerate` then `alembic upgrade head` inside the backend container. Use after changing a SQLAlchemy model. |
| `make migrate-apply` | Runs `alembic upgrade head` only — applies existing migrations without generating a new one. |
| `make shell-back` | Opens a bash shell inside the running backend container. |
| `make nuke` | Stops containers and deletes the database volume. **Destructive — asks for typed confirmation.** |
| `make status` | Shows `docker compose ps` output. |

### Local backend targets

| Target | What it does |
|--------|-------------|
| `make back-install` | Creates `backend/.venv` and installs all packages from `backend/requirements.txt`. |
| `make back-dev` | Starts FastAPI with `--reload` on `:8000`. Loads `.env` automatically. Requires `make back-install` first. |
| `make back-migrate` | Runs `alembic upgrade head` locally using the venv. |
| `make back-lint` | Runs `ruff check app/` inside `backend/`. |
| `make back-format` | Runs `ruff format app/` inside `backend/`. |

### Local frontend targets

| Target | What it does |
|--------|-------------|
| `make front-install` | Runs `npm ci` inside `frontend/`. |
| `make front-dev` | Starts Vite dev server on `:5173` with HMR. Requires `make front-install` first. |
| `make front-build` | Builds the production bundle to `frontend/dist/`. |
| `make front-preview` | Serves `frontend/dist/` on `:4173` for local preview. |

### Utility targets

| Target | What it does |
|--------|-------------|
| `make clean` | Removes `backend/.venv`, `frontend/node_modules`, `frontend/dist`, and all `__pycache__` directories. |
| `make help` | Prints the full target reference. |

## Rules for Makefile changes

- Always add new targets to the `help` output.
- Docker targets must guard against a missing `.env` before calling `docker compose`.
- Local targets must guard against a missing venv (`backend/.venv`) or `node_modules` before running.
- Destructive targets (`nuke`, any volume deletion) must ask for explicit confirmation.
- Never hardcode secrets or passwords in the Makefile.
