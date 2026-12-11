from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.core.database import get_session
from app.models.user import User
from app.schemas.user import LoginRequest, Token
from app.services.auth_service import authenticate_user

router = APIRouter()


@router.post("/login", response_model=Token)
async def login(
    payload: LoginRequest,
    session: AsyncSession = Depends(get_session),
):
    return await authenticate_user(session, payload)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(_: User = Depends(get_current_user)):
    # Stateless JWT — token discard is handled client-side
    return None
