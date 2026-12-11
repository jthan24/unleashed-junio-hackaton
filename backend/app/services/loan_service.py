from datetime import date, datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ItemStatus, LoanStatus, MovementType
from app.models.item import Item
from app.models.loan import Loan
from app.models.movement import Movement
from app.models.user import User
from app.schemas.loan import LoanCreate, ReturnCreate


async def create_loan(
    session: AsyncSession, payload: LoanCreate, current_user: User
) -> Loan:
    async with session.begin():
        item = await session.get(Item, payload.item_id)
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

        # RN-02: only DISPONIBLE items can be loaned
        if item.status != ItemStatus.DISPONIBLE:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Item is not available for loan. Current status: {item.status}",
            )

        # RN-05: insert PRESTAMO movement in same transaction
        movement = Movement(
            item_id=item.id,
            type=MovementType.PRESTAMO,
            quantity=1,
            origin=item.location,
            destination=None,
            user_id=current_user.id,
            authorizer_id=payload.authorizer_id,
            notes=None,
            occurred_at=datetime.now(timezone.utc),
        )
        session.add(movement)
        await session.flush()  # get movement.id before creating loan

        item.status = ItemStatus.PRESTADO
        item.updated_at = datetime.now(timezone.utc)

        loan = Loan(
            item_id=item.id,
            receiver_id=payload.receiver_id,
            deliverer_id=payload.deliverer_id,
            authorizer_id=payload.authorizer_id,
            planned_return_date=payload.planned_return_date,
            status=LoanStatus.PENDIENTE,
            movement_id=movement.id,
        )
        session.add(loan)

    await session.refresh(loan)
    return loan


async def register_return(
    session: AsyncSession, loan_id: UUID, payload: ReturnCreate, current_user: User
) -> Loan:
    async with session.begin():
        loan = await session.get(Loan, loan_id)
        if not loan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

        if loan.status != LoanStatus.PENDIENTE:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Loan is already closed",
            )

        item = await session.get(Item, loan.item_id)
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

        # RN-04: return_condition must be recorded
        loan.actual_return_date = payload.actual_return_date
        loan.return_condition = payload.return_condition
        loan.status = LoanStatus.DEVUELTO

        # Determine new item status based on condition
        condition_lower = payload.return_condition.lower()
        is_damaged = any(word in condition_lower for word in ["dañado", "roto", "damaged", "broken", "lost", "perdido"])
        item.status = ItemStatus.DAÑADO if is_damaged else ItemStatus.DISPONIBLE
        item.updated_at = datetime.now(timezone.utc)

        # RN-05: insert DEVOLUCION movement in same transaction
        movement = Movement(
            item_id=item.id,
            type=MovementType.DEVOLUCION,
            quantity=1,
            origin=None,
            destination=item.location,
            user_id=current_user.id,
            authorizer_id=None,
            notes=payload.notes,
            occurred_at=datetime.now(timezone.utc),
        )
        session.add(movement)

        # Record incident if damaged
        if is_damaged:
            loan.status = LoanStatus.INCIDENCIA
            incident = Movement(
                item_id=item.id,
                type=MovementType.INCIDENCIA,
                quantity=0,
                origin=None,
                destination=None,
                user_id=current_user.id,
                authorizer_id=None,
                notes=f"Damage reported on return: {payload.return_condition}",
                occurred_at=datetime.now(timezone.utc),
            )
            session.add(incident)

    await session.refresh(loan)
    return loan


async def list_loans(
    session: AsyncSession,
    status: Optional[LoanStatus] = None,
    item_id: Optional[UUID] = None,
) -> list[Loan]:
    query = select(Loan)
    if status:
        query = query.where(Loan.status == status)
    if item_id:
        query = query.where(Loan.item_id == item_id)
    query = query.order_by(Loan.created_at.desc())
    result = await session.execute(query)
    return list(result.scalars().all())


async def get_loan(session: AsyncSession, loan_id: UUID) -> Loan:
    loan = await session.get(Loan, loan_id)
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found"
        )
    return loan
