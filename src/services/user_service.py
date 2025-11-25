# src/services/user_service.py
"""
User business logic.
Uses repository instead of database queries.
Uses custom exceptions.
"""

from src.core.security import create_access_token, hash_password, verify_password
from src.exceptions import EmailAlreadyExistsException, InvalidCredentialsException, UserNotFoundException
from src.repositories.user_repository import UserRepository
from src.schemas.auth import Token
from src.schemas.user import UserCreate, UserOut


class UserService:
    """Service handling user business logic"""

    def __init__(self, user_repository: UserRepository):
        self.repository = user_repository

    def register_user(self, user_data: UserCreate) -> UserOut:
        """
        Register new user.
        Replaces: backend/routes/auth.py register_user endpoint logic
        """
        # Check if user exists
        if self.repository.exists_by_login(user_data.login):
            raise EmailAlreadyExistsException(user_data.login)

        # Create user
        hashed_password = hash_password(user_data.password)
        user = self.repository.create(login=user_data.login, hashed_password=hashed_password)
        self.repository.commit()
        self.repository.refresh(user)

        return UserOut.model_validate(user)

    def authenticate_user(self, login: str, password: str) -> Token:
        """
        Authenticate user and return token.
        """
        user = self.repository.find_by_login(login)

        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsException()

        access_token = create_access_token(subject=user.login)
        return Token(access_token=access_token, token_type="bearer")

    def get_user(self, user_id: int) -> UserOut:
        """Get user by ID"""
        user = self.repository.get(user_id)
        if not user:
            raise UserNotFoundException(user_id)
        return UserOut.model_validate(user)

    def get_user_by_login(self, login: str) -> UserOut:
        """Get user by login"""
        user = self.repository.find_by_login(login)
        if not user:
            raise UserNotFoundException(login)
        return UserOut.model_validate(user)
