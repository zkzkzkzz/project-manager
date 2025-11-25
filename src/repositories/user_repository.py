# src/repositories/user_repository.py
"""
User-specific database operations.
This is the ONLY place where User database queries happen.
"""

from sqlalchemy import select

from src.db.models import User
from src.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User database operations"""

    def __init__(self, session):
        super().__init__(User, session)

    def find_by_login(self, login: str) -> User | None:
        """Find user by login/username"""
        stmt = select(User).where(User.login == login)
        result = self.session.execute(stmt)
        return result.scalar_one_or_none()

    def exists_by_login(self, login: str) -> bool:
        """Check if user exists by login"""
        stmt = select(User.id).where(User.login == login)
        result = self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
