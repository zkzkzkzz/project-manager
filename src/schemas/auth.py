# src/schemas/auth.py
"""
Authentication schemas.
"""

from pydantic import BaseModel


class Token(BaseModel):
    """JWT token response"""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Data stored in JWT token"""

    subject: str | None = None  # Changed from Optional[str]
