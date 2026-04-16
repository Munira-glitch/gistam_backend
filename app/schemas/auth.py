from typing import Optional
from app.schemas.base import AppSchema
from app.schemas.user import UserPrivateResponse
from pydantic import field_validator


class TokenResponse(AppSchema):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(AppSchema):
    sub: str        # user id
    exp: int        # expiry timestamp
    type: str       # "access" or "refresh"


class RefreshTokenRequest(AppSchema):
    refresh_token: str


class RegisterResponse(AppSchema):
    user: UserPrivateResponse
    tokens: TokenResponse


class LoginResponse(AppSchema):
    user: UserPrivateResponse
    tokens: TokenResponse


class ChangePasswordRequest(AppSchema):
    current_password: str
    new_password: str
    confirm_password: str

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Passwords do not match")
        return v

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v