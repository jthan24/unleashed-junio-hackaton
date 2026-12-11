from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.enums import UserRole
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SEED_USERS = [
    {
        "name": "Administrador SENA",
        "email": settings.first_admin_email,
        "password": settings.first_admin_password,
        "role": UserRole.ADMINISTRADOR,
    },
    {
        "name": "Encargado Almacén",
        "email": settings.first_almacen_email,
        "password": settings.first_almacen_password,
        "role": UserRole.ALMACEN,
    },
    {
        "name": "Instructor Redes",
        "email": settings.first_instructor_email,
        "password": settings.first_instructor_password,
        "role": UserRole.INSTRUCTOR,
    },
]


async def run_seed(session: AsyncSession) -> None:
    result = await session.execute(select(User))
    if result.scalars().first() is not None:
        return

    for data in SEED_USERS:
        user = User(
            name=data["name"],
            email=data["email"],
            password=pwd_context.hash(data["password"]),
            role=data["role"],
        )
        session.add(user)

    await session.commit()
