# .kiro — Configuration Reference

This directory holds all Kiro configuration for the project. Everything here is version-controlled and applies to every team member who opens this workspace.

---

## Directory Structure

```
.kiro/
├── README.md                          # This file
│
├── steering/                          # Persistent instructions loaded into every Kiro session
│   ├── product.md                     # Product purpose, users, features, business rules
│   ├── tech.md                        # Full technology stack with versions and constraints
│   ├── structure.md                   # Folder layout, naming conventions, architectural rules
│   ├── backend.md                     # FastAPI/SQLAlchemy/Alembic/auth/error patterns
│   ├── frontend.md                    # Vue 3 script-setup, Pinia, Axios, router, components
│   ├── docker.md                      # Dockerfile patterns, Compose structure, env vars, CLI commands
│   ├── makefile.md                    # All make targets, rules for adding new targets
│   └── docs.md                        # README ownership, what each README must contain, update triggers
│
├── hooks/                             # Automatic actions triggered by agent events
│   ├── python-format-lint.json        # PostFileSave → ruff format + ruff check on backend/*.py
│   ├── vue-format-lint.json           # PostFileSave → prettier + eslint on frontend/*.vue|js|ts
│   ├── migration-reminder.json        # PostFileSave → reminds to run alembic when models change
│   ├── secret-guard.json              # PostFileSave → scans all saved files for hardcoded secrets
│   ├── router-schema-check.json       # PostFileSave → enforces router conventions on routers/*.py
│   ├── vue-conventions-check.json     # PostFileSave → enforces Vue conventions on *.vue files
│   ├── business-rules-check.json      # PostFileSave → verifies RN-01–RN-06 in services/*.py
│   ├── backend-readme-update.json     # PostFileSave → checks backend/README.md when config files change
│   └── frontend-readme-update.json    # PostFileSave → checks frontend/README.md when config files change
│
└── specs/
    └── inventory-management/
        ├── requirements.md            # User stories, acceptance criteria, MoSCoW, traceability
        ├── design.md                  # Architecture, data model, API endpoints, AI feature spec
        └── tasks.md                   # 56 implementation tasks across 10 phases
```

---

## Steering Files

Steering files are Markdown documents that Kiro loads automatically at the start of every session. They give Kiro persistent knowledge about the project so you never have to re-explain conventions.

| File | What it governs |
|------|----------------|
| `product.md` | Why the system exists, who uses it, what it must do, the 6 business rules |
| `tech.md` | Exact libraries and versions to use; explicit "do not use" list |
| `structure.md` | Where every file lives; naming rules for Python, Vue, and everything in between |
| `backend.md` | How to write routers, services, schemas, models, auth, and migrations |
| `frontend.md` | How to write Vue components, manage state, call APIs, handle errors |
| `docker.md` | How to write Dockerfiles and Compose, manage env vars, run common commands |
| `makefile.md` | Every make target, rules for adding targets, guard requirements |
| `docs.md` | README ownership table, required sections per README, file-change update triggers |

**To add a new steering file:** create a `.md` file in `.kiro/steering/`. It activates immediately in the next session.

**To temporarily disable one:** rename it with a leading `_` (e.g. `_docker.md`). Kiro will not load it.

---

## Hooks

Hooks run automatically when the agent saves a file. They require no manual invocation.

| File | Trigger | Matcher | Action |
|------|---------|---------|--------|
| `python-format-lint.json` | PostFileSave | `backend/.*\.py$` | `ruff format` + `ruff check --fix` |
| `vue-format-lint.json` | PostFileSave | `frontend/.*\.(vue\|js\|ts)$` | `prettier --write` + `eslint --fix` |
| `migration-reminder.json` | PostFileSave | `backend/app/models/.*\.py$` | Agent prompt: remind to generate Alembic migration |
| `secret-guard.json` | PostFileSave | All source files | Agent prompt: scan for hardcoded secrets |
| `router-schema-check.json` | PostFileSave | `backend/app/routers/.*\.py$` | Agent prompt: enforce router conventions |
| `vue-conventions-check.json` | PostFileSave | `frontend/src/.*\.vue$` | Agent prompt: enforce Vue script-setup conventions |
| `business-rules-check.json` | PostFileSave | `backend/app/services/.*\.py$` | Agent prompt: verify RN-01 through RN-06 |
| `backend-readme-update.json` | PostFileSave | `backend/(requirements\.txt\|Dockerfile\|app/core/config\.py\|app/routers/.*\.py)$` | Agent prompt: check backend/README.md for staleness |
| `frontend-readme-update.json` | PostFileSave | `frontend/(package\.json\|Dockerfile\|vite\.config\.js\|nginx\.conf\|src/router/.*\.js)$` | Agent prompt: check frontend/README.md for staleness |

**To disable a hook without deleting it:** set `"enabled": false` in the JSON file.

**To add a new hook:** create a `.json` file in `.kiro/hooks/` following the schema in any existing file. It activates at the next session start.

---

## Specs

The spec files are the single source of truth for what the system must do and how it should be built.

| File | Contents |
|------|----------|
| `requirements.md` | 9 user stories (HU-01–HU-09), acceptance criteria, MoSCoW table, 6 acceptance tests, traceability matrix |
| `design.md` | Technology stack, project structure, data model, full REST API surface, business logic guards, AI feature spec |
| `tasks.md` | 56 concrete tasks in 10 phases, each referencing the specific file, function, and library to use |

---

## Rules

- **Never commit `.env`** — use `.env.example` to document variables.
- **Never edit generated Alembic migrations** that have already been applied.
- **Never add secrets to any file in `.kiro/`** — the entire directory is version-controlled.
- Steering files and hooks apply to all developers; changes here affect the whole team.
