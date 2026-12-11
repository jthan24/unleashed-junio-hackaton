# Backend Conventions

## FastAPI Patterns

### Router structure
Every router file follows this pattern:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_session
from app.auth.dependencies import get_current_user, require_role
from app.schemas.item import ItemCreate, ItemRead
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])

@router.post("/", response_model=ItemRead, status_code=201)
async def create_item(
    payload: ItemCreate,
    session: AsyncSession = Depends(get_session),
    current_user = Depends(require_role("ALMACEN", "ADMINISTRADOR")),
):
    return await ItemService.create_item(session, payload, current_user)
```

- Routers never query the database directly — always delegate to a service.
- Use `response_model` on every endpoint.
- Use `status_code=201` for POST endpoints that create resources.

### Dependency injection
- `get_session` yields an `AsyncSession` from `AsyncSessionLocal`.
- `get_current_user` decodes the JWT and returns the `User` ORM object; raises HTTP 401 if invalid.
- `require_role(*roles)` calls `get_current_user` internally and raises HTTP 403 if the user's role is not in the allowed list.

## Service Layer Patterns

All business logic lives in `app/services/`. Services are classes with `@staticmethod` async methods or standalone async functions. Every method that mutates state uses a single transaction:

```python
async def create_loan(session: AsyncSession, payload: LoanCreate, current_user: User) -> Loan:
    async with session.begin():
        item = await session.get(Item, payload.item_id)
        if item.status != ItemStatus.DISPONIBLE:
            raise HTTPException(status_code=422, detail="Item is not available for loan")
        item.status = ItemStatus.PRESTADO
        movement = Movement(type=MovementType.PRESTAMO, item_id=item.id, user_id=current_user.id, ...)
        loan = Loan(...)
        session.add_all([movement, loan])
    return loan
```

Key rules:
- The movement audit row and the item state change always commit together (`session.begin()` block).
- Raise `HTTPException` from the service when a business rule is violated — not from the router.
- Never call `session.commit()` manually; let `session.begin()` handle it.

## Schema Patterns

All schemas use Pydantic v2. Use `model_validator(mode="after")` for cross-field validation:

```python
from pydantic import BaseModel, model_validator
from datetime import date

class LoanCreate(BaseModel):
    item_id: UUID
    planned_return_date: date

    @model_validator(mode="after")
    def return_date_must_be_future(self) -> "LoanCreate":
        if self.planned_return_date < date.today():
            raise ValueError("planned_return_date must be today or later")
        return self
```

- `*Create` schemas: input fields only, no `id` or timestamps.
- `*Read` schemas: include `id`, timestamps, and any computed/joined fields. Set `model_config = ConfigDict(from_attributes=True)`.
- `*Update` schemas: all fields optional using `Optional[type] = None`.

## SQLAlchemy Model Patterns

```python
import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Enum as SAEnum, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from app.models.enums import ItemStatus

class Base(DeclarativeBase):
    pass

class Item(Base):
    __tablename__ = "items"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[ItemStatus] = mapped_column(SAEnum(ItemStatus), nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
```

- All PKs are `uuid.UUID` with `default=uuid.uuid4`.
- Use `Mapped[]` typed columns (SQLAlchemy 2.0 style).
- Enums are defined once in `app/models/enums.py` and imported by both models and schemas.
- `occurred_at` on `Movement` is always set server-side, never trusted from client input.

## Auth Patterns

- JWT payload contains `sub` (user email) and `role`.
- Token expiry is controlled by `ACCESS_TOKEN_EXPIRE_MINUTES` env var.
- Logout is stateless — the client discards the token. No token blacklist in the MVP.
- Passwords are hashed with `passlib.context.CryptContext(schemes=["bcrypt"])` on write and verified with `pwd_context.verify()` on login.

## Error Handling

Use standard HTTP status codes:
- `400` — malformed request (Pydantic catches most of these automatically)
- `401` — missing or invalid JWT
- `403` — authenticated but insufficient role
- `404` — resource not found
- `409` — unique constraint violation (e.g. duplicate item code)
- `422` — business rule violation (e.g. loan on unavailable item, negative stock)

## Alembic Workflow

1. Change a SQLAlchemy model.
2. Run: `alembic revision --autogenerate -m "describe the change"`
3. Review the generated file in `alembic/versions/` before committing.
4. The container entrypoint runs `alembic upgrade head` automatically on startup.

Never edit a migration file that has already been applied to any environment.
