# Tasks: Intelligent Inventory, Loans, and Traceability Management System

Tasks are ordered by dependency. Complete each phase before moving to the next.

**Stack:** FastAPI · SQLAlchemy (async) · Alembic · PostgreSQL 16 · python-jose (JWT) · bcrypt · scikit-learn · Vue 3 + Vite · Pinia · Vue Router · Axios · Docker + Docker Compose

---

## Phase 1 — Project Scaffold and Infrastructure

- [ ] 1. Create `backend/` directory with `app/` package tree: `core/`, `auth/`, `models/`, `schemas/`, `routers/`, `services/`, `ml/`
- [ ] 2. Create `backend/requirements.txt` with pinned versions: `fastapi`, `uvicorn[standard]`, `sqlalchemy[asyncio]`, `asyncpg`, `alembic`, `pydantic-settings`, `python-jose[cryptography]`, `passlib[bcrypt]`, `scikit-learn`, `joblib`, `pandas`
- [ ] 3. Create `backend/app/core/config.py` — read all settings from environment variables using `pydantic-settings` (`DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`)
- [ ] 4. Create `backend/app/core/database.py` — async SQLAlchemy engine and `AsyncSessionLocal` factory using `DATABASE_URL`
- [ ] 5. Create `backend/app/main.py` — FastAPI app factory, register all routers, configure CORS to allow the frontend origin
- [ ] 6. Initialize Alembic (`alembic init alembic`), configure `alembic.ini` and `alembic/env.py` to use the async engine and import all SQLAlchemy models
- [ ] 7. Create `frontend/` directory with `npm create vite@latest` using the Vue template, install dependencies: `axios`, `vue-router@4`, `pinia`
- [ ] 8. Create `frontend/src/services/api.js` — Axios instance with `baseURL` from `VITE_API_BASE_URL`, request interceptor that attaches `Authorization: Bearer <token>` from Pinia auth store
- [ ] 9. Write `backend/Dockerfile`: base `python:3.12-slim`, install requirements, copy source, entrypoint runs `alembic upgrade head` then `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- [ ] 10. Write `frontend/Dockerfile`: multi-stage — build stage `node:20-alpine` runs `npm ci && npm run build`; serve stage `nginx:alpine` copies `/dist` and includes an Nginx config that proxies `/api/` to `http://backend:8000/`
- [ ] 11. Write root `docker-compose.yml` with three services: `postgres` (image `postgres:16`, healthcheck `pg_isready`), `backend` (build `./backend`, depends on postgres healthcheck, env vars from `.env`), `frontend` (build `./frontend`, depends on backend, port `5173:80`)
- [ ] 12. Create `.env.example` at repo root documenting all required environment variables

---

## Phase 2 — Database Models and Migrations

- [ ] 13. Create `backend/app/models/user.py` — SQLAlchemy `User` model with columns: `id` (UUID PK), `name`, `email` (unique), `password` (bcrypt hash), `role` (ENUM: ADMINISTRADOR, ALMACEN, INSTRUCTOR), `created_at`
- [ ] 14. Create `backend/app/models/item.py` — `Item` model: `id`, `code` (unique), `name`, `category`, `location`, `quantity` (INTEGER ≥ 0), `status` (ENUM: DISPONIBLE, PRESTADO, DAÑADO, DADO_DE_BAJA), `created_at`, `updated_at`
- [ ] 15. Create `backend/app/models/movement.py` — `Movement` model: `id`, `item_id` (FK), `type` (ENUM: INGRESO, SALIDA, TRASLADO, PRESTAMO, DEVOLUCION, INCIDENCIA), `quantity`, `origin`, `destination`, `user_id` (FK), `authorizer_id` (FK nullable), `notes`, `occurred_at` (server-set timestamp)
- [ ] 16. Create `backend/app/models/loan.py` — `Loan` model: `id`, `item_id` (FK), `receiver_id` (FK), `deliverer_id` (FK), `authorizer_id` (FK), `planned_return_date`, `actual_return_date` (nullable), `return_condition` (nullable), `status` (ENUM: PENDIENTE, DEVUELTO, INCIDENCIA), `movement_id` (FK)
- [ ] 17. Generate Alembic initial migration (`alembic revision --autogenerate -m "initial schema"`) and verify the generated SQL covers all four tables
- [ ] 18. Write a `backend/app/core/seed.py` script that creates one user per role (ADMINISTRADOR, ALMACEN, INSTRUCTOR) with hashed passwords, runs only if the `users` table is empty

---

## Phase 3 — Authentication (HU-09)

- [ ] 19. Create `backend/app/auth/jwt.py` — `create_access_token(data)` and `decode_access_token(token)` using `python-jose` with `SECRET_KEY` and `ALGORITHM` from config
- [ ] 20. Create `backend/app/auth/dependencies.py` — FastAPI dependency `get_current_user`: extracts and validates JWT from `Authorization` header, returns the `User` ORM object; dependency `require_role(*roles)` raises HTTP 403 if the user's role is not in the allowed list
- [ ] 21. Create `backend/app/schemas/user.py` — Pydantic v2 schemas: `UserCreate`, `UserRead`, `Token`, `LoginRequest`
- [ ] 22. Create `backend/app/routers/auth.py` — `POST /auth/login`: verify email + bcrypt password, return JWT; `POST /auth/logout`: no-op (stateless, token discard is client-side)
- [ ] 23. Create `frontend/src/stores/auth.js` — Pinia store with `token`, `user`, `role` state; `login(email, password)` action calling `POST /api/auth/login` and persisting token to `localStorage`; `logout()` action clearing state
- [ ] 24. Create `frontend/src/views/LoginView.vue` — email + password form, calls `auth.login()`, redirects to dashboard on success, shows error message on failure
- [ ] 25. Add navigation guard to `frontend/src/router/index.js` — redirect unauthenticated users to `/login` for all protected routes

---

## Phase 4 — Item Registration and Query (HU-01, HU-02)

- [ ] 26. Create `backend/app/schemas/item.py` — `ItemCreate`, `ItemUpdate`, `ItemRead` Pydantic schemas
- [ ] 27. Create `backend/app/services/item_service.py` — `create_item`, `get_item`, `list_items` (with name/location/category filters), `update_item`; `create_item` rejects duplicate `code` with HTTP 409
- [ ] 28. Create `backend/app/routers/items.py` — wire `GET /items`, `POST /items`, `GET /items/{id}`, `PATCH /items/{id}` to service methods; protect write endpoints with `require_role(ALMACEN, ADMINISTRADOR)`
- [ ] 29. Create `frontend/src/views/ItemsView.vue` — paginated table of items with search input (by name) and dropdowns to filter by location and category; each row links to `ItemDetailView`
- [ ] 30. Create `frontend/src/views/ItemFormView.vue` — form to register and edit an item; client-side required-field validation mirrors server-side rules; shows API error messages inline (PA-05)

---

## Phase 5 — Stock Movements (HU-06, HU-07)

- [ ] 31. Create `backend/app/schemas/movement.py` — `EntryCreate`, `WithdrawalCreate`, `TransferCreate`, `MovementRead`
- [ ] 32. Create `backend/app/services/movement_service.py`:
  - `register_entry`: inserts INGRESO movement, increments `item.quantity`, all in one transaction
  - `register_withdrawal`: checks `item.quantity >= requested` (RN-06), requires `authorizer_id` (RN-03), inserts SALIDA movement, decrements quantity, all in one transaction
  - `register_transfer`: inserts TRASLADO movement, updates `item.location`, all in one transaction
- [ ] 33. Create `backend/app/routers/movements.py` — `POST /movements/entry`, `POST /movements/withdrawal`, `POST /movements/transfer`; protect with `require_role(ALMACEN, ADMINISTRADOR)`
- [ ] 34. Create `frontend/src/views/MovementsView.vue` — tabbed form with three tabs: Entry, Withdrawal, Transfer; each tab has the relevant fields; item selector is a searchable dropdown populated from `GET /items`

---

## Phase 6 — Loan Management (HU-03, HU-04)

- [ ] 35. Create `backend/app/schemas/loan.py` — `LoanCreate` (with Pydantic validator: `planned_return_date >= today`), `ReturnCreate`, `LoanRead`
- [ ] 36. Create `backend/app/services/loan_service.py`:
  - `create_loan`: checks `item.status == DISPONIBLE` (RN-02), sets status to PRESTADO, inserts PRESTAMO movement, creates Loan record — all in one transaction
  - `register_return`: closes loan, inserts DEVOLUCION movement, sets `item.status = DISPONIBLE` (or DAÑADO if condition indicates damage); quantity unchanged on damage/loss (RN-04)
- [ ] 37. Create `backend/app/routers/loans.py` — `GET /loans`, `POST /loans`, `PATCH /loans/{id}/return`; protect write endpoints
- [ ] 38. Create `frontend/src/views/LoansView.vue` — table of loans filterable by status (PENDIENTE / DEVUELTO / INCIDENCIA); overdue loans highlighted in red; each row has a "Register Return" button
- [ ] 39. Create `frontend/src/views/LoanFormView.vue` — form fields: item (searchable dropdown, only DISPONIBLE items), receiver, deliverer, authorizer (all user selectors), planned return date
- [ ] 40. Create `frontend/src/views/ReturnFormView.vue` — pre-fills loan data, fields: actual return date, physical condition, observations

---

## Phase 7 — Traceability (HU-05)

- [ ] 41. Add `GET /items/{id}/movements` to `backend/app/routers/items.py` — returns all movements for the item ordered by `occurred_at` DESC, joined with user names
- [ ] 42. Create `frontend/src/views/ItemDetailView.vue` — shows item metadata at the top; below it a chronological table of all movements (type, quantity, user, date, time, notes); accessible from the item list (PA-04)

---

## Phase 8 — Dashboard and Reports (HU-08, RQ-07)

- [ ] 43. Create `backend/app/routers/dashboard.py` — `GET /dashboard` returns: total items count, items by location (dict), pending loans count, overdue loans count (planned_return_date < today and status = PENDIENTE), low-stock items (quantity ≤ 2)
- [ ] 44. Create `backend/app/services/report_service.py` — `generate_consumption_csv`: queries all SALIDA movements with item name, quantity, notes (cohort/purpose), occurred_at, user name; returns CSV string
- [ ] 45. Create `backend/app/routers/reports.py` — `GET /reports/consumptions` streams the CSV with `Content-Disposition: attachment; filename="consumptions.csv"` (PA-06)
- [ ] 46. Create `frontend/src/views/DashboardView.vue` — KPI cards (total items, pending loans, overdue count, low-stock count), items-by-location bar chart using native `<canvas>` or a lightweight lib; link to reports page
- [ ] 47. Create `frontend/src/views/ReportsView.vue` — "Download consumptions CSV" button that calls `GET /api/reports/consumptions` and triggers browser download; also shows AI prediction card (wired in Phase 9)

---

## Phase 9 — AI Consumption Prediction (RQ-09)

- [ ] 48. Create `backend/app/ml/trainer.py` — queries SALIDA movements grouped by week per item, trains a `LinearRegression` model (features: week index, item category encoded), serializes each model to `/app/ml/models/{item_id}.pkl` using `joblib`; falls back to rolling 4-week average if fewer than 4 data points
- [ ] 49. Create `backend/app/ml/predictor.py` — `predict_consumption(item_id, db)`: loads the saved model (or retrains if missing), returns `{ predicted_units_next_30d: int, confidence: "low"|"medium"|"high" }` where confidence is "high" if ≥ 8 weeks of history, "medium" if 4–7, "low" otherwise
- [ ] 50. Add `GET /reports/predict/{item_id}` to `backend/app/routers/reports.py`
- [ ] 51. Add a "Predicted demand (next 30 days)" card to `frontend/src/views/ItemDetailView.vue` — calls `GET /api/reports/predict/{id}` and displays the value with the confidence label

---

## Phase 10 — Validation and Polish

- [ ] 52. Run all acceptance tests manually: PA-01 (register laptop), PA-02 (loan kit → status PRESTADO), PA-03 (return → status DISPONIBLE), PA-04 (traceability shows all movements), PA-05 (item without name rejected), PA-06 (CSV downloads)
- [ ] 53. Verify all business rules: RN-01 unique code, RN-02 no loan if not DISPONIBLE, RN-03 authorizer required on withdrawals, RN-04 condition recorded on return, RN-05 every movement has user+timestamp, RN-06 no negative quantities
- [ ] 54. Add `frontend/src/components/AlertBanner.vue` — reusable component for API error and success messages used across all forms
- [ ] 55. Add loading spinners to all async operations in Vue views
- [ ] 56. Verify `docker compose up --build` starts cleanly, migrations run, seed users are created, and the full flow works end-to-end: register item → entry → withdrawal → loan → return → traceability view → CSV export → AI prediction
