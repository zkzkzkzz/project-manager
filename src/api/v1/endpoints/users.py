"""
User endpoints.
"""

from fastapi import APIRouter, status

from src.api.dependencies import CurrentUserDep, UserServiceDep
from src.schemas.user import UserOut

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.get(
    "/me",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
)
async def get_current_user(
    current_user: CurrentUserDep,
    service: UserServiceDep,
) -> UserOut:
    """
    Returns profile from currently logged-in user
    """
    return service.get_user(current_user.id)


@router.get(
    "/{user_id}",
    response_model=UserOut,
    status_code=status.HTTP_200_OK,
    summary="Get user by ID",
)
async def get_user(
    user_id: int,
    service: UserServiceDep,
    _current_user: CurrentUserDep,
) -> UserOut:
    """
    Returns user by id.
    """
    return service.get_user(user_id)
