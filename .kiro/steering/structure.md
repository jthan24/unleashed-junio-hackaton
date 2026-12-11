# Project Structure

## Repository Layout

```
/
├── .env.example                        # Documents all required environment variables (never commit .env)
├── docker-compose.yml                  # Wires postgres, backend, and frontend services
│
├── backend/
│   ├── README.md                       # Backend-scoped run instructions: venv, uvicorn, Alembic, env vars
│   ├── Dockerfile                      # python:3.12-slim; entrypoint runs migrations then uvicorn
│   ├── requirements.txt                # Pinned Python dependencies
│   ├── alembic.ini                     # Alembic configuration
│   ├── alembic/
│   │   └── versions/                   # Auto-generated migration files — never edit manually
│   └── app/
│       ├── main.py                     # FastAPI app factory; registers all routers; configures CORS
│       ├── core/
│       │   ├── config.py               # pydantic-settings Settings class; all config from env vars
│       │   └── database.py             # Async SQLAlchemy engine + AsyncSessionLocal factory
│       ├── auth/
│       │   ├── jwt.py                  # create_access_token / decode_access_token (python-jose)
│       │   └── dependencies.py         # get_current_user and require_role(*roles) FastAPI dependencies
│       ├── models/                     # SQLAlchemy ORM models (one file per table)
│       │   ├── user.py
│       │   ├── item.py
│       │   ├── movement.py
│       │   └── loan.py
│       ├── schemas/                    # Pydantic v2 request/response schemas (one file per domain)
│       │   ├── user.py
│       │   ├── item.py
│       │   ├── movement.py
│       │   └── loan.py
│       ├── routers/                    # FastAPI routers; thin — delegate logic to services
│       │   ├── auth.py                 # POST /auth/login, /auth/logout
│       │   ├── items.py                # CRUD + GET /items/{id}/movements
│       │   ├── movements.py            # POST /movements/entry|withdrawal|transfer
│       │   ├── loans.py                # GET/POST /loans, PATCH /loans/{id}/return
│       │   ├── dashboard.py            # GET /dashboard
│       │   └── reports.py             # GET /reports/consumptions, GET /reports/predict/{item_id}
│       ├── services/                   # Business logic; all DB mutations happen here inside transactions
│       │   ├── item_service.py
│       │   ├── movement_service.py
│       │   ├── loan_service.py
│       │   └── report_service.py
│       └── ml/
│           ├── models/                 # Serialized .pkl files (gitignored); generated at runtime
│           ├── trainer.py              # Trains LinearRegression per item from SALIDA history
│           └── predictor.py           # Loads model, returns prediction + confidence level
│
└── frontend/
    ├── README.md                       # Frontend-scoped run instructions: npm, Vite, env vars, routes
    ├── Dockerfile                      # Multi-stage: node:20-alpine build → nginx:alpine serve
    ├── package.json
    ├── vite.config.js                  # Proxy /api → http://backend:8000 for local dev
    └── src/
        ├── main.js                     # Vue app bootstrap; registers router and Pinia
        ├── App.vue                     # Root component with NavBar and <RouterView>
        ├── router/
        │   └── index.js                # Route definitions; auth guard redirects to /login if no token
        ├── stores/
        │   └── auth.js                 # Pinia store: token, user, role; login/logout actions
        ├── services/
        │   └── api.js                  # Axios instance; JWT interceptor; base URL from VITE_API_BASE_URL
        ├── views/                      # One file per page/route
        │   ├── LoginView.vue
        │   ├── DashboardView.vue
        │   ├── ItemsView.vue
        │   ├── ItemDetailView.vue      # Traceability timeline + AI prediction card
        │   ├── ItemFormView.vue
        │   ├── LoansView.vue
        │   ├── LoanFormView.vue
        │   ├── ReturnFormView.vue
        │   ├── MovementsView.vue       # Tabbed: Entry / Withdrawal / Transfer
        │   ├── ReportsView.vue
        │   └── UsersView.vue
        └── components/                 # Reusable UI pieces
            ├── NavBar.vue
            ├── KpiCard.vue
            ├── DataTable.vue
            └── AlertBanner.vue
```

## Naming Conventions

| Artifact              | Convention                        | Example                        |
|-----------------------|-----------------------------------|--------------------------------|
| Python files          | `snake_case`                      | `item_service.py`              |
| Python classes        | `PascalCase`                      | `ItemCreate`, `LoanService`    |
| Python functions      | `snake_case`                      | `register_return()`            |
| SQLAlchemy models     | Singular `PascalCase`             | `Item`, `Movement`, `Loan`     |
| Pydantic schemas      | `PascalCase` + suffix             | `ItemCreate`, `ItemRead`       |
| FastAPI routers       | Plural noun                       | `items.py`, `loans.py`         |
| Vue files             | `PascalCase`                      | `ItemDetailView.vue`           |
| Vue views             | Suffix `View`                     | `LoansView.vue`                |
| Vue components        | Descriptive `PascalCase`          | `KpiCard.vue`, `AlertBanner.vue` |
| Pinia stores          | Suffix `Store` in variable names  | `const authStore = useAuthStore()` |
| API service functions | Verb + noun                       | `fetchItems()`, `createLoan()` |

## Architectural Rules

- **Routers are thin.** They validate input (via Pydantic) and call a service. No DB queries inside routers.
- **Services own transactions.** All mutations use `async with session.begin()` so the movement audit row and the item update commit together or not at all.
- **One Axios instance.** All frontend API calls go through `src/services/api.js`. Never import Axios directly in a component.
- **No Options API.** All Vue components use `<script setup>` with the Composition API.
- **Env vars only.** No hardcoded URLs, passwords, or secrets anywhere in source files.
- **Migrations are auto-generated.** Run `alembic revision --autogenerate` after changing a model. Never write migration SQL by hand unless Alembic cannot infer it.
