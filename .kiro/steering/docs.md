# Documentation Conventions

## README files

Every top-level service folder owns a focused README scoped to that service only.

| File | Scope |
|------|-------|
| `README.md` | Project-level overview and history (iteration log) |
| `INSTRUCTIONS.md` | Full cross-service run instructions: Docker Compose, local backend, local frontend |
| `backend/README.md` | Running the FastAPI service in isolation: venv setup, local uvicorn, Alembic, env vars, API doc URLs |
| `frontend/README.md` | Running the Vue SPA in isolation: npm install, Vite dev server, build, env vars, route reference |

### What each service README must contain

**`backend/README.md`**
- Python version requirement
- Steps to create a venv and install `requirements.txt`
- Environment variables the service reads (table with name, required flag, description)
- How to apply Alembic migrations locally
- How to start the dev server (`uvicorn --reload`)
- How to start via Docker Compose (service-only command)
- Code quality commands (ruff lint + format)
- Project layout (directory tree limited to `backend/`)
- Seed credentials table
- Troubleshooting section

**`frontend/README.md`**
- Node version requirement
- How to create `frontend/.env.local` and what `VITE_API_BASE_URL` controls
- Steps to install with `npm ci`
- How to start the Vite dev server
- How to build for production and preview
- How to start via Docker Compose (service-only command)
- Environment variables table
- Project layout (directory tree limited to `frontend/`)
- Route reference table
- Vue conventions summary
- Troubleshooting section

### When to update a service README

Update `backend/README.md` when any of these change:
- `backend/requirements.txt` (new dependency or version bump)
- `backend/Dockerfile` (entrypoint, base image, or build steps)
- `backend/app/core/config.py` (new or removed settings)
- Any router file in `backend/app/routers/` that changes the public API surface
- The Alembic workflow (new env var, different command)

Update `frontend/README.md` when any of these change:
- `frontend/package.json` (new dependency or script)
- `frontend/Dockerfile` (build or serve stage changes)
- `frontend/vite.config.js` (proxy rules, build targets)
- `frontend/src/router/index.js` (new or removed routes)
- `frontend/nginx.conf` (proxy rules or static serving config)

Update `INSTRUCTIONS.md` when any cross-service workflow changes: ports, Compose service names, make targets, or the full-stack startup sequence.

Update `Makefile` comments and the `help` target whenever a target is added, removed, or renamed.

## Rules

- Service READMEs do not duplicate full-stack Docker instructions — they link to `INSTRUCTIONS.md` for that.
- Every code block in a README must be copy-paste runnable. Never include placeholder commands that would fail without substitution.
- Keep troubleshooting sections up to date: each entry maps one symptom to one cause and one fix.
- Do not add marketing language or feature descriptions to READMEs — focus on "how to run" and "how to develop".
