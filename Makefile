# =============================================================================
# Inventory Management System — Makefile
# =============================================================================
# Usage: make <target>
# Run `make help` to list all available targets.

.DEFAULT_GOAL := help
SHELL         := /bin/bash

BACKEND_DIR  := backend
FRONTEND_DIR := frontend
VENV_DIR     := $(BACKEND_DIR)/.venv
PYTHON       := $(VENV_DIR)/bin/python
PIP          := $(VENV_DIR)/bin/pip

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
.PHONY: help
help:
	@echo ""
	@echo "  Inventory Management System"
	@echo "  ==========================="
	@echo ""
	@echo "  Docker (recommended)"
	@echo "  --------------------"
	@echo "  make setup          Copy .env.example → .env and generate a SECRET_KEY"
	@echo "  make up             Build images and start all services"
	@echo "  make down           Stop and remove containers"
	@echo "  make restart        down + up"
	@echo "  make logs           Follow logs for all services"
	@echo "  make logs-back      Follow backend logs only"
	@echo "  make logs-front     Follow frontend logs only"
	@echo "  make migrate        Generate + apply Alembic migrations inside container"
	@echo "  make migrate-apply  Apply existing migrations only"
	@echo "  make seed-smoke     Populate the database with realistic demo data"
	@echo "  make shell-back     Open a bash shell inside the backend container"
	@echo "  make nuke           Stop containers and wipe the database volume (destructive)"
	@echo ""
	@echo "  Local — Backend"
	@echo "  ---------------"
	@echo "  make back-install   Create venv and install Python dependencies"
	@echo "  make back-dev       Run FastAPI dev server on :8000"
	@echo "  make back-migrate   Run Alembic migrations locally"
	@echo "  make back-lint      Run ruff check on backend source"
	@echo "  make back-format    Run ruff format on backend source"
	@echo ""
	@echo "  Local — Frontend"
	@echo "  ----------------"
	@echo "  make front-install  Install Node dependencies"
	@echo "  make front-dev      Run Vite dev server on :5173"
	@echo "  make front-build    Build production bundle"
	@echo "  make front-preview  Preview production build on :4173"
	@echo ""
	@echo "  Utilities"
	@echo "  ---------"
	@echo "  make clean          Remove venv, node_modules, __pycache__, dist"
	@echo "  make status         Show running container status"
	@echo ""

# ---------------------------------------------------------------------------
# Docker targets
# ---------------------------------------------------------------------------
.PHONY: setup
setup:
	@if [ -f .env ]; then \
		echo "  .env already exists — skipping copy."; \
	else \
		cp .env.example .env; \
		echo "  Created .env from .env.example"; \
	fi
	@SECRET=$$(python3 -c "import secrets; print(secrets.token_hex(32))" 2>/dev/null || openssl rand -hex 32); \
	sed -i "s|replace_with_32_byte_random_hex|$$SECRET|g" .env; \
	echo "  Generated SECRET_KEY"
	@echo ""
	@echo "  Open .env and set POSTGRES_PASSWORD and seed user passwords before running 'make up'."

.PHONY: up
up:
	@if [ ! -f .env ]; then echo "  ERROR: .env not found. Run 'make setup' first."; exit 1; fi
	docker compose up --build -d
	@echo ""
	@echo "  Services started:"
	@echo "    Frontend  → http://localhost:5173"
	@echo "    Backend   → http://localhost:8000"
	@echo "    API docs  → http://localhost:8000/docs"
	@echo ""
	@echo "  Run 'make migrate' if this is a fresh database."

.PHONY: down
down:
	docker compose down

.PHONY: restart
restart: down up

.PHONY: logs
logs:
	docker compose logs -f

.PHONY: logs-back
logs-back:
	docker compose logs -f backend

.PHONY: logs-front
logs-front:
	docker compose logs -f frontend

.PHONY: migrate
migrate:
	docker compose exec backend alembic revision --autogenerate -m "$(shell date +'%Y%m%d_%H%M%S')_auto"
	docker compose exec backend alembic upgrade head
	@echo "  Migration generated and applied."

.PHONY: migrate-apply
migrate-apply:
	docker compose exec backend alembic upgrade head
	@echo "  Migrations applied."

.PHONY: shell-back
shell-back:
	docker compose exec backend bash

.PHONY: nuke
nuke:
	@echo "  WARNING: This will delete all database data."
	@read -p "  Type 'yes' to confirm: " confirm; \
	if [ "$$confirm" = "yes" ]; then \
		docker compose down -v; \
		echo "  Containers stopped and volumes removed."; \
	else \
		echo "  Aborted."; \
	fi

.PHONY: seed-smoke
seed-smoke:
	@if [ ! "$$(docker compose ps --status running --services 2>/dev/null | grep backend)" ]; then \
		echo "  ERROR: backend container is not running. Run 'make up' first."; exit 1; \
	fi
	docker compose exec backend python scripts/seed_smoke.py

.PHONY: status
status:
	docker compose ps

# ---------------------------------------------------------------------------
# Local backend targets
# ---------------------------------------------------------------------------
.PHONY: back-install
back-install:
	python3 -m venv $(VENV_DIR)
	$(PIP) install --upgrade pip
	$(PIP) install -r $(BACKEND_DIR)/requirements.txt
	@echo "  Backend venv ready at $(VENV_DIR)"

.PHONY: back-dev
back-dev:
	@if [ ! -f .env ]; then echo "  ERROR: .env not found. Run 'make setup' first."; exit 1; fi
	@if [ ! -f $(PYTHON) ]; then echo "  ERROR: venv not found. Run 'make back-install' first."; exit 1; fi
	cd $(BACKEND_DIR) && \
		export $$(grep -v '^#' ../.env | xargs) && \
		$(abspath $(PYTHON)) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

.PHONY: back-migrate
back-migrate:
	@if [ ! -f $(PYTHON) ]; then echo "  ERROR: venv not found. Run 'make back-install' first."; exit 1; fi
	cd $(BACKEND_DIR) && \
		export $$(grep -v '^#' ../.env | xargs) && \
		$(abspath $(PYTHON)) -m alembic upgrade head

.PHONY: back-lint
back-lint:
	@if [ ! -f $(PYTHON) ]; then echo "  ERROR: venv not found. Run 'make back-install' first."; exit 1; fi
	cd $(BACKEND_DIR) && $(abspath $(PYTHON)) -m ruff check app/

.PHONY: back-format
back-format:
	@if [ ! -f $(PYTHON) ]; then echo "  ERROR: venv not found. Run 'make back-install' first."; exit 1; fi
	cd $(BACKEND_DIR) && $(abspath $(PYTHON)) -m ruff format app/

# ---------------------------------------------------------------------------
# Local frontend targets
# ---------------------------------------------------------------------------
.PHONY: front-install
front-install:
	cd $(FRONTEND_DIR) && npm ci
	@echo "  Frontend dependencies installed."

.PHONY: front-dev
front-dev:
	@if [ ! -d $(FRONTEND_DIR)/node_modules ]; then echo "  ERROR: node_modules not found. Run 'make front-install' first."; exit 1; fi
	cd $(FRONTEND_DIR) && npm run dev

.PHONY: front-build
front-build:
	@if [ ! -d $(FRONTEND_DIR)/node_modules ]; then echo "  ERROR: node_modules not found. Run 'make front-install' first."; exit 1; fi
	cd $(FRONTEND_DIR) && npm run build

.PHONY: front-preview
front-preview:
	@if [ ! -d $(FRONTEND_DIR)/dist ]; then echo "  ERROR: dist not found. Run 'make front-build' first."; exit 1; fi
	cd $(FRONTEND_DIR) && npm run preview

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------
.PHONY: clean
clean:
	rm -rf $(VENV_DIR)
	rm -rf $(FRONTEND_DIR)/node_modules
	rm -rf $(FRONTEND_DIR)/dist
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	@echo "  Cleaned venv, node_modules, dist, and __pycache__."
