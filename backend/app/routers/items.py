from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.models.enums import UserRole
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.schemas.movement import MovementRead
from app.services.item_service import create_item, get_item, list_items, update_item
from app.services.movement_service import list_item_movements

router = APIRouter()

ALL_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR, UserRole.INSTRUCTOR)
WRITE_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR)


@router.get("", response_model=list[ItemRead])
async def read_items(
    name: Optional[str] = None,
    location: Optional[str] = None,
    category: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await list_items(session, name=name, location=location, category=category)


@router.post("", response_model=ItemRead, status_code=201)
async def register_item(
    payload: ItemCreate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*WRITE_ROLES)),
):
    return await create_item(session, payload)


@router.get("/{item_id}", response_model=ItemRead)
async def read_item(
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await get_item(session, item_id)


@router.patch("/{item_id}", response_model=ItemRead)
async def patch_item(
    item_id: UUID,
    payload: ItemUpdate,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*WRITE_ROLES)),
):
    return await update_item(session, item_id, payload)


@router.get("/{item_id}/movements", response_model=list[MovementRead])
async def read_item_movements(
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await list_item_movements(session, item_id)
