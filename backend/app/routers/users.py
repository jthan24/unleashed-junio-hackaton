from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.models.enums import UserRole
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import create_user, list_users

router = APIRouter()


@router.get("/", response_model=list[UserRead])
async def read_users(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(UserRole.ADMINISTRADOR, UserRole.ALMACEN, UserRole.INSTRUCTOR)),
):
    return await list_users(session)


@router.post("/", response_model=UserRead, status_code=201)
async def register_user(
    payload: UserCreate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(UserRole.ADMINISTRADOR)),
):
    return await create_user(session, payload)
