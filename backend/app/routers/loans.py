from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import require_role
from app.core.database import get_session
from app.models.enums import LoanStatus, UserRole
from app.models.user import User
from app.schemas.loan import LoanCreate, LoanRead, ReturnCreate
from app.services.loan_service import create_loan, get_loan, list_loans, register_return

router = APIRouter()

ALL_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR, UserRole.INSTRUCTOR)
WRITE_ROLES = (UserRole.ALMACEN, UserRole.ADMINISTRADOR)


@router.get("", response_model=list[LoanRead])
async def read_loans(
    status: Optional[LoanStatus] = None,
    item_id: Optional[UUID] = None,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await list_loans(session, status=status, item_id=item_id)


@router.post("", response_model=LoanRead, status_code=201)
async def register_loan(
    payload: LoanCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_role(*WRITE_ROLES)),
):
    return await create_loan(session, payload, current_user)


@router.get("/{loan_id}", response_model=LoanRead)
async def read_loan(
    loan_id: UUID,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_role(*ALL_ROLES)),
):
    return await get_loan(session, loan_id)


@router.patch("/{loan_id}/return", response_model=LoanRead)
async def return_loan(
    loan_id: UUID,
    payload: ReturnCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_role(*WRITE_ROLES)),
):
    return await register_return(session, loan_id, payload, current_user)
