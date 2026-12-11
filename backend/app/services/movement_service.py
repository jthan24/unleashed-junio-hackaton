from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import MovementType
from app.models.item import Item
from app.models.movement import Movement
from app.models.user import User
from app.schemas.movement import EntryCreate, TransferCreate, WithdrawalCreate


async def _get_item_or_404(session: AsyncSession, item_id: UUID) -> Item:
    item = await session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


async def register_entry(
    session: AsyncSession, payload: EntryCreate, current_user: User
) -> Movement:
    async with session.begin():
        item = await _get_item_or_404(session, payload.item_id)

        # RN-05: increment quantity and record movement in same transaction
        item.quantity += payload.quantity
        item.updated_at = datetime.now(timezone.utc)

        movement = Movement(
            item_id=item.id,
            type=MovementType.INGRESO,
            quantity=payload.quantity,
            origin=payload.origin,
            destination=item.location,
            user_id=current_user.id,
            authorizer_id=None,
            notes=payload.notes,
            occurred_at=datetime.now(timezone.utc),
        )
        session.add(movement)

    await session.refresh(movement)
    return movement


async def register_withdrawal(
    session: AsyncSession, payload: WithdrawalCreate, current_user: User
) -> Movement:
    async with session.begin():
        item = await _get_item_or_404(session, payload.item_id)

        # RN-06: reject if stock would go negative
        if item.quantity < payload.quantity:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Insufficient stock. Available: {item.quantity}, requested: {payload.quantity}",
            )

        # RN-03: authorizer_id is required (enforced in schema + here for clarity)
        if not payload.authorizer_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Withdrawals require an authorizer",
            )

        # RN-05: decrement quantity and record movement in same transaction
        item.quantity -= payload.quantity
        item.updated_at = datetime.now(timezone.utc)

        movement = Movement(
            item_id=item.id,
            type=MovementType.SALIDA,
            quantity=payload.quantity,
            origin=item.location,
            destination=None,
            user_id=current_user.id,
            authorizer_id=payload.authorizer_id,
            notes=payload.notes,
            occurred_at=datetime.now(timezone.utc),
        )
        session.add(movement)

    await session.refresh(movement)
    return movement


async def register_transfer(
    session: AsyncSession, payload: TransferCreate, current_user: User
) -> Movement:
    async with session.begin():
        item = await _get_item_or_404(session, payload.item_id)

        origin = item.location

        # RN-05: update location and record movement in same transaction
        item.location = payload.destination
        item.updated_at = datetime.now(timezone.utc)

        movement = Movement(
            item_id=item.id,
            type=MovementType.TRASLADO,
            quantity=payload.quantity,
            origin=origin,
            destination=payload.destination,
            user_id=current_user.id,
            authorizer_id=payload.authorizer_id,
            notes=payload.notes,
            occurred_at=datetime.now(timezone.utc),
        )
        session.add(movement)

    await session.refresh(movement)
    return movement


async def list_item_movements(
    session: AsyncSession, item_id: UUID
) -> list[Movement]:
    from sqlalchemy import select

    await _get_item_or_404(session, item_id)
    result = await session.execute(
        select(Movement)
        .where(Movement.item_id == item_id)
        .order_by(Movement.occurred_at.desc())
    )
    return list(result.scalars().all())
