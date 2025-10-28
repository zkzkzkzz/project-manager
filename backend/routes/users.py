from fastapi import APIRouter, Depends

import backend.db.models as db_models
from backend.core.security import get_current_user
from backend.schemas.user import UserOut

router = APIRouter()


@router.get("/me", response_model=UserOut, tags=["Oauth2scheme"])
async def get_me(current_user: db_models.User = Depends(get_current_user)):
    return current_user
