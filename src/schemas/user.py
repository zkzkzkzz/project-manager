# src/schemas/user.py
"""
User schemas.
"""

import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserBase(BaseModel):
    """Base user fields"""

    login: str = Field(..., min_length=3, max_length=50, description="Username (3-50 characters)")


class UserCreate(UserBase):
    """Schema for user registration"""

    password: str = Field(
        ...,
        min_length=8,
        max_length=100,
        description="Password (8-100 characters, requires A-Z, a-z, 0-9)",
    )

    model_config = ConfigDict(extra="forbid")

    @classmethod
    @field_validator("password")
    def password_validator(cls, value: str) -> str:
        """Validate password strength"""
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain a digit")
        return value


class UserOut(UserBase):
    """Schema for user responses (no password)"""

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """Schema for login - OAuth2 compatible"""

    username: str  # OAuth2 spec requires 'username' field
    password: str

    model_config = ConfigDict(extra="forbid")
