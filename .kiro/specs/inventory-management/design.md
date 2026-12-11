# Design: Intelligent Inventory, Loans, and Traceability Management System

## Technology Stack

| Layer       | Technology                          | Version  | Notes                                      |
|-------------|-------------------------------------|----------|--------------------------------------------|
| Backend     | FastAPI                             | ≥ 0.111  | Async REST API, auto-generates OpenAPI docs |
| ORM         | SQLAlchemy (async)                  | ≥ 2.0    | Declarative models, async sessions         |
| Migrations  | Alembic                             | ≥ 1.13   | Auto-generates migration scripts from models |
| Auth        | python-jose (JWT) + passlib/bcrypt  | latest   | Stateless JWT tokens, bcrypt password hashing |
| ML / AI     | scikit-learn                        | ≥ 1.4    | Linear regression for consumption prediction |
| DB          | PostgreSQL                          | 16       | Primary data store                         |
| DB driver   | asyncpg                             | latest   | Async PostgreSQL driver for SQLAlchemy     |
| Frontend    | Vue 3 + Vite                        | Vue 3.4  | Composition API, single-file components    |
| HTTP client | Axios                               | latest   | API calls from frontend to backend         |
| Routing     | Vue Router 4                        | latest   | Client-side SPA routing                    |
| State       | Pinia                               | latest   | Lightweight store for auth + shared state  |
| Containers  | Docker + Docker Compose             | latest   | One container per service                  |

---

## Project Structure

```
/
├── docker-compose.yml              # Wires backend, frontend, and postgres together
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   │   └── versions/               # Auto-generated migration files
│   └── app/
│       ├── main.py                 # FastAPI app factory, router registration, CORS
│       ├── core/
│       │   ├── config.py           # Settings from environment variables (pydantic-settings)
│       │   └── database.py         # Async SQLAlchemy engine + session factory
│       ├── auth/
│       │   ├── jwt.py              # Token creation and verification (python-jose)
│       │   └── dependencies.py     # FastAPI dependencies: get_current_user, require_role
│       ├── models/
│       │   ├── user.py
│       │   ├── item.py
│       │   ├── movement.py
│       │   └── loan.py
│       ├── schemas/                # Pydantic v2 request/response models
│       │   ├── user.py
│       │   ├── item.py
│       │   ├── movement.py
│       │   └── loan.py
│       ├── routers/
│       │   ├── auth.py             # POST /auth/login, /auth/logout
│       │   ├── items.py            # CRUD + search
│       │   ├── movements.py        # Entry, withdrawal, transfer
│       │   ├── loans.py            # Loan + return
│       │   ├── dashboard.py        # GET /dashboard
│       │   └── reports.py          # GET /reports/consumptions (CSV)
│       ├── services/               # Business logic layer (guards, transactions)
│       │   ├── item_service.py
│       │   ├── movement_service.py
│       │   ├── loan_service.py
│       │   └── report_service.py
│       └── ml/
│           ├── trainer.py          # Trains LinearRegression model on movement history
│           └── predictor.py        # Loads model, exposes predict_consumption()
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.js                 # Vue app bootstrap
        ├── App.vue
        ├── router/
        │   └── index.js            # Route definitions + auth guard
        ├── stores/
        │   └── auth.js             # Pinia store: token, user, login/logout actions
        ├── services/
        │   └── api.js              # Axios instance with base URL + JWT interceptor
        ├── views/
        │   ├── LoginView.vue
        │   ├── DashboardView.vue
        │   ├── ItemsView.vue        # List + search + filters
        │   ├── ItemDetailView.vue   # Traceability timeline
        │   ├── ItemFormView.vue     # Register / edit item
        │   ├── LoansView.vue        # Pending loans list
        │   ├── LoanFormView.vue     # Register loan
        │   ├── ReturnFormView.vue   # Register return
        │   ├── MovementsView.vue    # Entry / withdrawal / transfer forms
        │   ├── ReportsView.vue      # CSV export + AI prediction
        │   └── UsersView.vue        # User management (admin only)
        └── components/
            ├── NavBar.vue
            ├── KpiCard.vue
            ├── DataTable.vue
            └── AlertBanner.vue
```

---

## Container Architecture

### `docker-compose.yml` (root)

Three services:

| Service    | Build context | Port mapping  | Depends on |
|------------|---------------|---------------|------------|
| `postgres`  | official image | 5432:5432    | —          |
| `backend`  | `./backend`   | 8000:8000     | postgres   |
| `frontend` | `./frontend`  | 5173:80       | backend    |

The backend waits for Postgres using a healthcheck (`pg_isready`). Alembic migrations run as the backend container entrypoint before `uvicorn` starts.

### `backend/Dockerfile`

- Base image: `python:3.12-slim`
- Installs `requirements.txt`
- Copies app source
- Entrypoint: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000`

### `frontend/Dockerfile`

- **Build stage:** `node:20-alpine` — runs `npm ci && npm run build`
- **Serve stage:** `nginx:alpine` — serves the `/dist` output on port 80
- Nginx config proxies `/api/` requests to `http://backend:8000/` to avoid CORS issues in production

---

## Environment Variables

All secrets and config live in environment variables, never in source code.

### Backend (`.env` or Docker Compose `environment`)
```
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/inventory
SECRET_KEY=<random 32-byte hex>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
FIRST_ADMIN_EMAIL=admin@sena.edu.co
FIRST_ADMIN_PASSWORD=<set at deploy>
```

### Frontend
```
VITE_API_BASE_URL=http://localhost:8000
```

---

## Data Model

### `users`
| Column      | Type        | Notes                                      |
|-------------|-------------|--------------------------------------------|
| id          | UUID PK     |                                            |
| name        | VARCHAR     | Required                                   |
| email       | VARCHAR     | Unique, used as login username             |
| password    | VARCHAR     | bcrypt hash                                |
| role        | ENUM        | ADMINISTRADOR, ALMACEN, INSTRUCTOR         |
| created_at  | TIMESTAMP   |                                            |

### `items`
| Column      | Type        | Notes                                      |
|-------------|-------------|--------------------------------------------|
| id          | UUID PK     | (RN-01)                                    |
| code        | VARCHAR     | Unique human-readable code                 |
| name        | VARCHAR     | Required                                   |
| category    | VARCHAR     | equipment, tool, consumable, kit           |
| location    | VARCHAR     | 608, 609, Taller Redes, Acopio             |
| quantity    | INTEGER     | ≥ 0 enforced at service layer (RN-06)      |
| status      | ENUM        | DISPONIBLE, PRESTADO, DAÑADO, DADO_DE_BAJA |
| created_at  | TIMESTAMP   |                                            |
| updated_at  | TIMESTAMP   |                                            |

### `movements`
| Column         | Type      | Notes                                                              |
|----------------|-----------|--------------------------------------------------------------------|
| id             | UUID PK   |                                                                    |
| item_id        | UUID FK   | → items                                                            |
| type           | ENUM      | INGRESO, SALIDA, TRASLADO, PRESTAMO, DEVOLUCION, INCIDENCIA        |
| quantity       | INTEGER   |                                                                    |
| origin         | VARCHAR   | Nullable                                                           |
| destination    | VARCHAR   | Nullable                                                           |
| user_id        | UUID FK   | Responsible user (RN-05)                                           |
| authorizer_id  | UUID FK   | Nullable — required for SALIDA and PRESTAMO (RN-03)                |
| notes          | TEXT      | Nullable                                                           |
| occurred_at    | TIMESTAMP | Set by server, not client (RN-05)                                  |

### `loans`
| Column               | Type      | Notes                                      |
|----------------------|-----------|--------------------------------------------|
| id                   | UUID PK   |                                            |
| item_id              | UUID FK   | → items                                    |
| receiver_id          | UUID FK   | → users                                    |
| deliverer_id         | UUID FK   | → users                                    |
| authorizer_id        | UUID FK   | → users                                    |
| planned_return_date  | DATE      | ≥ loan creation date                       |
| actual_return_date   | DATE      | Nullable until returned                    |
| return_condition     | VARCHAR   | Nullable until returned                    |
| status               | ENUM      | PENDIENTE, DEVUELTO, INCIDENCIA            |
| movement_id          | UUID FK   | → movements (the PRESTAMO row)             |

---

## API Endpoints

### Auth
| Method | Path           | Auth required | Description                        |
|--------|----------------|---------------|------------------------------------|
| POST   | /auth/login    | No            | Returns JWT access token           |
| POST   | /auth/logout   | Yes           | Client-side token discard (stateless) |

### Items
| Method | Path               | Auth required | Description                                        |
|--------|--------------------|---------------|----------------------------------------------------|
| GET    | /items             | Yes           | List with optional `?name=&location=&category=`    |
| POST   | /items             | ALMACEN+      | Register new item                                  |
| GET    | /items/{id}        | Yes           | Item detail                                        |
| PATCH  | /items/{id}        | ALMACEN+      | Update fields                                      |

### Movements
| Method | Path                      | Auth required | Description                       |
|--------|---------------------------|---------------|-----------------------------------|
| GET    | /items/{id}/movements     | Yes           | Full traceability for one item    |
| POST   | /movements/entry          | ALMACEN+      | Stock entry (INGRESO)             |
| POST   | /movements/withdrawal     | ALMACEN+      | Consumable withdrawal (SALIDA)    |
| POST   | /movements/transfer       | ALMACEN+      | Location transfer (TRASLADO)      |

### Loans
| Method | Path                   | Auth required | Description                       |
|--------|------------------------|---------------|-----------------------------------|
| GET    | /loans                 | Yes           | List with optional `?status=&item_id=` |
| POST   | /loans                 | ALMACEN+      | Register loan                     |
| PATCH  | /loans/{id}/return     | ALMACEN+      | Register return                   |

### Dashboard & Reports
| Method | Path                        | Auth required | Description                      |
|--------|-----------------------------|---------------|----------------------------------|
| GET    | /dashboard                  | Yes           | KPI summary                      |
| GET    | /reports/consumptions       | ALMACEN+      | CSV download                     |
| GET    | /reports/predict/{item_id}  | Yes           | AI consumption prediction        |

---

## Key Business Logic

**Loan creation guard (RN-02):**
`item_service` checks `item.status == DISPONIBLE` before creating a loan. Returns HTTP 422 otherwise.

**Stock floor guard (RN-06):**
`movement_service` checks `item.quantity - requested >= 0` before any SALIDA. Returns HTTP 422 otherwise.

**Date guard:**
`planned_return_date >= today` enforced by Pydantic validator in the loan schema.

**Audit on every write (RN-05):**
Every `service` method that mutates an item inserts a `movements` row in the same SQLAlchemy async transaction (using `async with session.begin()`).

**Return resolution:**
`loan_service.register_return()` closes the loan, inserts a DEVOLUCION movement, and sets `item.status = DISPONIBLE`. If condition indicates damage or loss, status becomes `DAÑADO` and quantity stays unchanged.

---

## AI Feature — Local Consumption Prediction (RQ-09)

**What it does:** Given an item ID, predict how many units will be consumed in the next 30 days based on historical SALIDA movements.

**Model:** `sklearn.linear_model.LinearRegression` trained on weekly aggregated SALIDA quantities per item.

**Training trigger:** `trainer.py` is called once at startup if no model file exists, and can be re-triggered via a background task.

**Storage:** Trained model serialized with `joblib` to a local file (`/app/ml/models/{item_id}.pkl`). Falls back to a simple rolling average if fewer than 4 weeks of history exist.

**API:** `GET /reports/predict/{item_id}` returns `{ "item_id": "...", "predicted_units_next_30d": 12, "confidence": "low|medium|high" }`.

**Frontend:** Shown as a card on the item detail view with a plain-language label ("Estimated demand next 30 days: 12 units").

---

## MVP Scope for Hackathon Day

Ordered by priority for the 8-hour window:

1. Docker Compose up (Postgres + backend + frontend all running)
2. Auth (login, JWT, protected routes)
3. Item CRUD + search/filter
4. Stock entry and consumable withdrawal
5. Loan creation and return
6. Dashboard KPIs
7. Traceability view per item
8. CSV consumption report
9. AI consumption prediction endpoint + UI card
