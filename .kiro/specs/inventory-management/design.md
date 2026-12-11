# Design: Intelligent Inventory, Loans, and Traceability Management System

## Architecture Overview

A web application with three layers:

- **Frontend:** Single-page application (dashboard + forms)
- **Backend:** REST API handling business logic, auth, and audit
- **Database:** Relational database storing items, movements, users, and loans

The hackathon MVP targets an 8-hour build window, so the design favors simplicity and fast delivery over extensibility.

---

## Data Model

### `items` — Inventory items
| Column       | Type       | Notes                                      |
|--------------|------------|--------------------------------------------|
| id           | UUID / PK  | Unique identifier (RN-01)                  |
| code         | string     | Human-readable unique code                 |
| name         | string     | Required                                   |
| category     | string     | e.g. equipment, tool, consumable, kit      |
| location     | string     | e.g. "608", "609", "Taller Redes", "Acopio"|
| quantity     | integer    | ≥ 0 (RN-06)                                |
| status       | enum       | Disponible, Prestado, Dañado, Dado de baja |
| created_at   | timestamp  |                                            |
| updated_at   | timestamp  |                                            |

### `movements` — Audit log of all stock changes (RN-05)
| Column         | Type      | Notes                                        |
|----------------|-----------|----------------------------------------------|
| id             | UUID / PK |                                              |
| item_id        | FK        | References `items`                           |
| type           | enum      | INGRESO, SALIDA, TRASLADO, PRESTAMO, DEVOLUCION, INCIDENCIA |
| quantity       | integer   |                                              |
| origin         | string    | Location before movement (nullable)          |
| destination    | string    | Location after movement (nullable)           |
| user_id        | FK        | Responsible user (RN-05)                     |
| authorizer_id  | FK        | Authorizing user (RN-03, nullable)           |
| notes          | text      | Observations / incident description          |
| occurred_at    | timestamp | Date and time of movement (RN-05)            |

### `loans` — Loan lifecycle
| Column              | Type      | Notes                                      |
|---------------------|-----------|--------------------------------------------|
| id                  | UUID / PK |                                            |
| item_id             | FK        | References `items`                         |
| receiver_id         | FK        | User receiving the item                    |
| deliverer_id        | FK        | User delivering the item                   |
| authorizer_id       | FK        | User authorizing the loan                  |
| planned_return_date | date      | Cannot precede loan date                   |
| actual_return_date  | date      | Nullable until returned                    |
| return_condition    | string    | Physical state at return                   |
| status              | enum      | PENDIENTE, DEVUELTO, INCIDENCIA            |
| movement_id         | FK        | References the PRESTAMO movement row       |

### `users`
| Column     | Type      | Notes                                   |
|------------|-----------|-----------------------------------------|
| id         | UUID / PK |                                         |
| name       | string    |                                         |
| email      | string    | Unique                                  |
| password   | string    | Hashed                                  |
| role       | enum      | ADMINISTRADOR, ALMACEN, INSTRUCTOR      |

---

## API Endpoints (REST)

### Auth
| Method | Path           | Description          |
|--------|----------------|----------------------|
| POST   | /auth/login    | Authenticate user    |
| POST   | /auth/logout   | Invalidate session   |

### Items
| Method | Path               | Description                         |
|--------|--------------------|-------------------------------------|
| GET    | /items             | List/search items (name, location, category) |
| POST   | /items             | Register new item                   |
| GET    | /items/:id         | Get item detail                     |
| PATCH  | /items/:id         | Update item fields                  |

### Movements
| Method | Path                    | Description                             |
|--------|-------------------------|-----------------------------------------|
| GET    | /items/:id/movements    | Full traceability for one item          |
| POST   | /movements/entry        | Register stock entry (INGRESO)          |
| POST   | /movements/withdrawal   | Register consumable withdrawal (SALIDA) |
| POST   | /movements/transfer     | Register location transfer (TRASLADO)   |

### Loans
| Method | Path               | Description                         |
|--------|--------------------|-------------------------------------|
| GET    | /loans             | List loans (filter: pending, item)  |
| POST   | /loans             | Register new loan                   |
| PATCH  | /loans/:id/return  | Register return and condition       |

### Reports & Dashboard
| Method | Path                   | Description                            |
|--------|------------------------|----------------------------------------|
| GET    | /dashboard             | Aggregated KPIs for the dashboard      |
| GET    | /reports/consumptions  | Consumption report (exportable CSV)    |

---

## Key Business Logic

**Loan creation guard (RN-02):**  
Before creating a loan, verify `item.status` is `Disponible`. Reject with HTTP 422 if not.

**Stock floor guard (RN-06):**  
Before any `SALIDA` movement, verify `item.quantity - requested_quantity >= 0`. Reject if the result would be negative.

**Date guard (HU-03 criterion 3):**  
`planned_return_date >= loan creation date`, enforced at the API layer.

**Audit on every write (RN-05):**  
Every endpoint that changes item state or quantity inserts a row in `movements` within the same database transaction.

**Return resolution:**  
On `PATCH /loans/:id/return`, the API updates `loan.status`, records `return_condition`, inserts a `DEVOLUCION` movement, and sets `item.status = Disponible` — unless the condition records damage or loss, in which case status becomes `Dañado` and quantity is not incremented.

---

## AI Feature Suggestions (RQ-09 / hackathon differentiator)

At least one of the following to satisfy the hackathon AI requirement:

1. **Consumption prediction:** Given a cohort (ficha) start date and historical withdrawal patterns, predict materials needed. Can be a simple linear regression or an LLM-generated summary.
2. **Loan overdue alert:** Use an ML classifier or rule engine to flag loans likely to be overdue based on item type and borrower history.
3. **Natural-language inventory search:** An LLM-backed `/search` endpoint that accepts free-text queries and maps them to structured filters.

---

## MVP Scope for Hackathon Day

Prioritized deliverables for the 8-hour window:

1. Authentication (login/logout, role check on protected routes)
2. Item CRUD with status management
3. Stock entry and consumable withdrawal
4. Loan creation and return
5. Dashboard with pending loans and stock-by-location counts
6. Traceability view per item
7. Consumptions report (CSV export)
8. One AI-powered feature (recommendation: natural-language search or consumption prediction)
