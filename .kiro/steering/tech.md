# Technology Stack

## Backend
| Concern        | Library / Tool               | Notes                                               |
|----------------|------------------------------|-----------------------------------------------------|
| Framework      | FastAPI ≥ 0.111              | Async, OpenAPI docs auto-generated at `/docs`       |
| ORM            | SQLAlchemy ≥ 2.0 (async)     | Declarative models, `AsyncSession`                  |
| Migrations     | Alembic ≥ 1.13               | Auto-generate from models; run at container startup |
| DB driver      | asyncpg                      | Async PostgreSQL driver                             |
| Validation     | Pydantic v2                  | All request/response schemas; use `model_validator` for cross-field rules |
| Config         | pydantic-settings            | All settings read from environment variables via `Settings` class in `app/core/config.py` |
| Auth           | python-jose[cryptography]    | JWT creation and verification                       |
| Password hash  | passlib[bcrypt]              | bcrypt hashing; never store plain text passwords    |
| AI / ML        | scikit-learn ≥ 1.4 + joblib  | Local `LinearRegression` for consumption prediction; models serialized to `/app/ml/models/` |
| Data wrangling | pandas                       | Used only inside `ml/trainer.py` for aggregation    |
| Runtime        | Python 3.12                  |                                                     |

## Frontend
| Concern        | Library / Tool       | Notes                                               |
|----------------|----------------------|-----------------------------------------------------|
| Framework      | Vue 3.4+             | Composition API only (`<script setup>`)             |
| Build tool     | Vite                 | Dev server + production build                       |
| Routing        | Vue Router 4         | History mode; auth guard on all protected routes    |
| State          | Pinia                | Auth store persists token to `localStorage`         |
| HTTP           | Axios                | Single instance in `src/services/api.js`; JWT interceptor attached |

## Database
| Concern   | Choice         | Notes                              |
|-----------|----------------|------------------------------------|
| Engine    | PostgreSQL 16  | Only supported database            |
| UUIDs     | `uuid4()`      | All primary keys are UUIDs         |
| Enums     | PostgreSQL native ENUM types | Mirrored as Python `enum.Enum` in SQLAlchemy models |

## Infrastructure
| Concern        | Choice                  | Notes                                                   |
|----------------|-------------------------|---------------------------------------------------------|
| Containers     | Docker + Docker Compose | One container per service: `postgres`, `backend`, `frontend` |
| Backend image  | `python:3.12-slim`      | Entrypoint: `alembic upgrade head && uvicorn ...`       |
| Frontend image | `node:20-alpine` (build) → `nginx:alpine` (serve) | Multi-stage; Nginx proxies `/api/` to backend |
| Secrets        | `.env` file             | Never committed; `.env.example` documents all variables |

## Do Not Use
- Do not introduce Django, Flask, or any other web framework alongside FastAPI.
- Do not use JavaScript `fetch` directly; always use the shared Axios instance.
- Do not use the Options API in Vue components; use `<script setup>` exclusively.
- Do not store secrets or connection strings in source code.
- Do not use synchronous SQLAlchemy sessions in the FastAPI app; always use `AsyncSession`.
