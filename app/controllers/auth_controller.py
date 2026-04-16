from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas.user import UserCreate, UserLogin
from app.schemas.auth import RegisterResponse, LoginResponse, RefreshTokenRequest, TokenResponse
from app.services.auth_service import AuthService
from app.middleware.rate_limit import limiter


@limiter.limit("5/minute")
async def register(
    request: Request,
    data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> RegisterResponse:
    return await AuthService(db).register(data)


@limiter.limit("10/minute")
async def login(
    request: Request,
    data: UserLogin,
    db: AsyncSession = Depends(get_db)
) -> LoginResponse:
    return await AuthService(db).login(data.identifier, data.password)


async def refresh(
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    return await AuthService(db).refresh(data.refresh_token)