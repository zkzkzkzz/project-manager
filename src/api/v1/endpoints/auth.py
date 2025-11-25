# src/api/v1/endpoints/auth.py
"""
Authentication endpoints - API layer only.
"""

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from src.api.dependencies import UserServiceDep, get_user_service
from src.schemas.auth import Token
from src.schemas.user import UserCreate, UserOut

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    service: UserServiceDep,  # No default value, comes AFTER user_data
):
    """
    Register new user.
    Service layer handles all logic.
    """
    return service.register_user(user_data)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), service: UserServiceDep = Depends(get_user_service)):
    """
    Login user and get token.
    """
    return service.authenticate_user(login=form_data.username, password=form_data.password)
