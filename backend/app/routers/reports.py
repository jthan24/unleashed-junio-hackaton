from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.ml.predictor import predict_consumption
from app.models.enums import UserRole
from app.services.report_service import generate_consumption_csv

router = APIRouter()

ALL_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR, UserRole.INSTRUCTOR)
WRITE_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR)


@router.get("/consumptions", response_model=None)
async def consumption_report(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*WRITE_ROLES)),
):
    csv_content = await generate_consumption_csv(session)
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=consumptions.csv"},
    )


@router.get("/predict/{item_id}", response_model=dict)
async def predict(
    item_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await predict_consumption(session, item_id)
