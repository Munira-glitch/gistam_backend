import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.auth_repository import AuthRepository
from app.schemas.user import UserCreate
from app.schemas.auth import RegisterResponse, LoginResponse
from app.models.user import User
from app.utils.security import hash_password, verify_password, create_token_pair


class AuthService:
    def __init__(self, db: AsyncSession):
        self.repo = AuthRepository(db)

    async def register(self, data: UserCreate) -> RegisterResponse:
        if await self.repo.get_by_email(data.email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        if await self.repo.get_by_username(data.username):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

        user = User(
            id=uuid.uuid4(),
            username=data.username,
            email=data.email,
            password_hash=hash_password(data.password),
            display_name=data.display_name or data.username,
        )
        user = await self.repo.create(user)
        tokens = create_token_pair(user.id)

        return RegisterResponse(user=user, tokens=tokens)

    # ✅ FIXED: now inside class
    async def login(self, identifier: str, password: str) -> LoginResponse:
        user = await self.repo.get_by_email(identifier)
        if not user:
            user = await self.repo.get_by_username(identifier)

        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is inactive")

        if user.is_suspended:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is suspended")

        tokens = create_token_pair(user.id)
        return LoginResponse(user=user, tokens=tokens)

    async def refresh(self, refresh_token: str) -> dict:
        from app.utils.security import decode_token

        payload = decode_token(refresh_token)

        if not payload or payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        user = await self.repo.get_by_id(uuid.UUID(payload["sub"]))
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

        return create_token_pair(user.id)