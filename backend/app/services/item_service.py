from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import Item
from app.schemas.item import ItemCreate, ItemUpdate


async def create_item(session: AsyncSession, payload: ItemCreate) -> Item:
    # RN-01: reject duplicate code
    existing = await session.execute(select(Item).where(Item.code == payload.code))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An item with code '{payload.code}' already exists",
        )

    item = Item(**payload.model_dump())
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def get_item(session: AsyncSession, item_id: UUID) -> Item:
    item = await session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


async def list_items(
    session: AsyncSession,
    name: Optional[str] = None,
    location: Optional[str] = None,
    category: Optional[str] = None,
) -> list[Item]:
    query = select(Item)
    if name:
        query = query.where(Item.name.ilike(f"%{name}%"))
    if location:
        query = query.where(Item.location == location)
    if category:
        query = query.where(Item.category == category)
    query = query.order_by(Item.name)
    result = await session.execute(query)
    return list(result.scalars().all())


async def update_item(
    session: AsyncSession, item_id: UUID, payload: ItemUpdate
) -> Item:
    item = await get_item(session, item_id)
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(item, field, value)
    await session.commit()
    await session.refresh(item)
    return item
