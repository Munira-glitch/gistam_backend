from fastapi import APIRouter
from app.controllers.auth_controller import register, login, refresh
from app.schemas.auth import RegisterResponse, LoginResponse, TokenResponse
from app.schemas.user import UserCreate, UserLogin
from app.schemas.auth import RefreshTokenRequest

router = APIRouter(prefix="/auth", tags=["Auth"])

router.post("/register", response_model=RegisterResponse)(register)
router.post("/login", response_model=LoginResponse)(login)
router.post("/refresh", response_model=TokenResponse)(refresh)