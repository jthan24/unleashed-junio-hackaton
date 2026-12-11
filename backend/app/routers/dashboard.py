from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.models.enums import UserRole
from app.services.report_service import get_dashboard_kpis

router = APIRouter()


@router.get("/", response_model=dict)
async def dashboard(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(UserRole.ALMACEN, UserRole.ADMINISTRADOR, UserRole.INSTRUCTOR)),
):
    return await get_dashboard_kpis(session)
