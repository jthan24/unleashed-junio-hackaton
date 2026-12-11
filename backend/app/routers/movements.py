from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.movement import EntryCreate, MovementRead, TransferCreate, WithdrawalCreate
from app.services.movement_service import (
    register_entry,
    register_transfer,
    register_withdrawal,
)

router = APIRouter()

WRITE_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR)


@router.post("/entry", response_model=MovementRead, status_code=201)
async def entry(
    payload: EntryCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_role(*WRITE_ROLES)),
):
    return await register_entry(session, payload, current_user)


@router.post("/withdrawal", response_model=MovementRead, status_code=201)
async def withdrawal(
    payload: WithdrawalCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_role(*WRITE_ROLES)),
):
    return await register_withdrawal(session, payload, current_user)


@router.post("/transfer", response_model=MovementRead, status_code=201)
async def transfer(
    payload: TransferCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_role(*WRITE_ROLES)),
):
    return await register_transfer(session, payload, current_user)
