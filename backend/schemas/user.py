# backend/schemas/user.py
import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserBase(BaseModel):
    login: str = Field(..., min_length=3, max_length=50, description="Username (3-50 characters)")


class UserCreate(UserBase):
    """Schema for user registration"""

    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password (8-100 characters, requires A-Z, a-z, 0-9)",
    )

    @classmethod
    @field_validator("password")
    def password_validator(cls, value):
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain a digit")
        return value


class UserOut(UserBase):
    """Schema for user response (no password)"""

    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login"""

    username: str  #  OAuth2PasswordRequestForm expects 'username'
    password: str
    model_config = ConfigDict(extra="forbid")
