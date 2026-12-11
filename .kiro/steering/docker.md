# Docker and Infrastructure Conventions

## Service Overview

The application runs as three containers orchestrated by Docker Compose:

| Service    | Image                              | Port       | Role                          |
|------------|------------------------------------|------------|-------------------------------|
| `postgres`  | `postgres:16`                     | 5432       | Primary database              |
| `backend`  | Built from `./backend/Dockerfile`  | 8000       | FastAPI REST API              |
| `frontend` | Built from `./frontend/Dockerfile` | 5173 → 80  | Vue SPA served by Nginx       |

## `docker-compose.yml` Structure

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      timeout: 5s
      retries: 10

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file: .env
    depends_on:
      postgres:
        condition: service_healthy

  frontend:
    build: ./frontend
    ports:
      - "5173:80"
    depends_on:
      - backend

volumes:
  postgres_data:
```

Rules:
- `backend` must wait for `postgres` via `condition: service_healthy`, not just `depends_on`.
- Never use `depends_on` without a healthcheck condition for the database dependency.
- All secrets come from `.env` via `env_file`; never hardcode them in `docker-compose.yml`.
- The `postgres_data` named volume persists data across `docker compose down` restarts. Use `docker compose down -v` only when you intentionally want to wipe the database.

## `backend/Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
```

Rules:
- Copy `requirements.txt` before the rest of the source so Docker layer cache is reused when only code changes.
- The entrypoint always runs `alembic upgrade head` before starting uvicorn — migrations are never skipped.
- Do not use `CMD` alongside `ENTRYPOINT` for the migration+server pattern; keep them in a single shell command.

## `frontend/Dockerfile`

```dockerfile
# Stage 1 — build
FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2 — serve
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

Rules:
- Always use `npm ci` (not `npm install`) in the build stage for reproducible installs.
- Copy `package*.json` before the rest of the source so the `npm ci` layer is cached.
- The final image contains only Nginx + the compiled `/dist` — no Node.js, no source code.

## `frontend/nginx.conf`

```nginx
server {
    listen 80;

    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;  # required for Vue Router history mode
    }

    location /api/ {
        proxy_pass http://backend:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

The `/api/` proxy is what allows the frontend container to reach the backend by service name. The `try_files` fallback is required for Vue Router history mode — without it, direct URL access returns 404.

## Environment Variables

All variables are defined in `.env` (never committed) and documented in `.env.example`.

```bash
# .env.example

# PostgreSQL
POSTGRES_USER=inventory_user
POSTGRES_PASSWORD=changeme
POSTGRES_DB=inventory_db

# Backend
DATABASE_URL=postgresql+asyncpg://inventory_user:changeme@postgres:5432/inventory_db
SECRET_KEY=replace_with_32_byte_random_hex
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
FIRST_ADMIN_EMAIL=admin@sena.edu.co
FIRST_ADMIN_PASSWORD=changeme

# Frontend (build-time)
VITE_API_BASE_URL=http://localhost:8000
```

Rules:
- `DATABASE_URL` uses `postgresql+asyncpg://` (async driver). Using `postgresql://` will cause SQLAlchemy to fail.
- `VITE_` prefix is required for Vite to expose variables to the browser bundle. Never prefix secrets with `VITE_`.
- For local development without Docker, `VITE_API_BASE_URL=http://localhost:8000`. Inside Docker the Nginx proxy handles routing, so this variable is only used in dev mode.

## Common Commands

```bash
# First run — build images and start all services
docker compose up --build

# Start without rebuilding
docker compose up

# Rebuild a single service after code changes
docker compose up --build backend

# View logs for a specific service
docker compose logs -f backend

# Open a shell inside the running backend container
docker compose exec backend bash

# Run Alembic manually inside the container
docker compose exec backend alembic revision --autogenerate -m "add column"
docker compose exec backend alembic upgrade head

# Wipe database and start fresh (destructive)
docker compose down -v && docker compose up --build
```

## `.gitignore` Entries Required

```
.env
backend/app/ml/models/*.pkl
```

The `.env` file must never be committed. The `.pkl` model files are generated at runtime and are environment-specific.
