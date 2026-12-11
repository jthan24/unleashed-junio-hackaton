from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import AsyncSessionLocal
from app.core.seed import run_seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSessionLocal() as session:
        await run_seed(session)
    yield


app = FastAPI(
    title="Inventory Management API",
    description="Sistema Inteligente de Gestión de Inventarios, Préstamos y Trazabilidad",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://frontend"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.routers import auth, items, movements, loans, dashboard, reports, users
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(items.router, prefix="/items", tags=["items"])
app.include_router(movements.router, prefix="/movements", tags=["movements"])
app.include_router(loans.router, prefix="/loans", tags=["loans"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(users.router, prefix="/users", tags=["users"])


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}
