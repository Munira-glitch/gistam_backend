# app/schemas/user.py
import uuid
from datetime import datetime, date
from pydantic import EmailStr, field_validator
from typing import Optional
from app.schemas.base import AppSchema



class UserCreate(AppSchema):
    username: str
    email: EmailStr
    password: str
    display_name: Optional[str] = None

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.replace("_", "").isalnum():
            raise ValueError("Username must be alphanumeric (underscores allowed)")
        if len(v) < 3 or len(v) > 30:
            raise ValueError("Username must be between 3 and 30 characters")
        return v.lower()

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 bytes")
        return v


class UserLogin(AppSchema):
    identifier: str      # accepts either username or email
    password: str

    @field_validator("identifier")
    @classmethod
    def identifier_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Username or email is required")
        return v.strip().lower()
class NotificationPreferences(AppSchema):
    likes: bool = True
    comments: bool = True
    reposts: bool = True
    new_followers: bool = True
    mentions: bool = True

class UserUpdate(AppSchema):
    display_name: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    show_location: Optional[bool] = None
    website_url: Optional[str] = None
    date_of_birth: Optional[date] = None
    show_date_of_birth: Optional[bool] = None
    show_activity_status: Optional[bool] = None
    is_private: Optional[bool] = None
    notification_preferences: Optional[NotificationPreferences] = None  # ← add this


class UserPublicResponse(AppSchema):
    id: uuid.UUID
    username: str
    display_name: Optional[str]
    bio: Optional[str]
    avatar_url: Optional[str]
    header_url: Optional[str]
    location: Optional[str]
    show_location: bool
    website_url: Optional[str]
    is_verified: bool
    is_private: bool
    created_at: datetime


class UserPrivateResponse(UserPublicResponse):
    email: str
    phone_number: Optional[str]
    date_of_birth: Optional[date]
    show_date_of_birth: bool
    show_activity_status: bool
    is_active: bool
    email_verified_at: Optional[datetime]
    updated_at: datetime

   



