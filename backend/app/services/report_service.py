import csv
import io
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ItemStatus, LoanStatus, MovementType
from app.models.item import Item
from app.models.loan import Loan
from app.models.movement import Movement
from app.models.user import User


async def get_dashboard_kpis(session: AsyncSession) -> dict:
    # Total items count
    total_items_result = await session.execute(select(func.count()).select_from(Item))
    total_items = total_items_result.scalar()

    # Items by location
    location_result = await session.execute(
        select(Item.location, func.count().label("count"))
        .group_by(Item.location)
    )
    items_by_location = {row.location: row.count for row in location_result}

    # Pending loans count
    pending_result = await session.execute(
        select(func.count()).select_from(Loan).where(Loan.status == LoanStatus.PENDIENTE)
    )
    pending_loans = pending_result.scalar()

    # Overdue loans count (pending past planned return date)
    today = date.today()
    overdue_result = await session.execute(
        select(func.count())
        .select_from(Loan)
        .where(Loan.status == LoanStatus.PENDIENTE)
        .where(Loan.planned_return_date < today)
    )
    overdue_loans = overdue_result.scalar()

    # Low stock items (quantity <= 2)
    low_stock_result = await session.execute(
        select(Item).where(Item.quantity <= 2).where(Item.status == ItemStatus.DISPONIBLE)
    )
    low_stock_items = [
        {"id": str(i.id), "code": i.code, "name": i.name, "quantity": i.quantity, "location": i.location}
        for i in low_stock_result.scalars().all()
    ]

    return {
        "total_items": total_items,
        "items_by_location": items_by_location,
        "pending_loans": pending_loans,
        "overdue_loans": overdue_loans,
        "low_stock_items": low_stock_items,
    }


async def generate_consumption_csv(session: AsyncSession) -> str:
    result = await session.execute(
        select(
            Movement.id,
            Movement.occurred_at,
            Movement.quantity,
            Movement.notes,
            Item.code.label("item_code"),
            Item.name.label("item_name"),
            Item.location.label("item_location"),
            User.name.label("user_name"),
        )
        .join(Item, Movement.item_id == Item.id)
        .join(User, Movement.user_id == User.id)
        .where(Movement.type == MovementType.SALIDA)
        .order_by(Movement.occurred_at.desc())
    )
    rows = result.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Date", "Item Code", "Item Name", "Location", "Quantity", "Cohort/Notes", "Responsible"])
    for row in rows:
        writer.writerow([
            str(row.id),
            row.occurred_at.strftime("%Y-%m-%d %H:%M"),
            row.item_code,
            row.item_name,
            row.item_location,
            row.quantity,
            row.notes or "",
            row.user_name,
        ])
    return output.getvalue()
