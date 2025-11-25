# src/api/v1/endpoints/users.py
"""
User endpoints - placeholder for now.
will follow the same pattern as auth.py
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/me")
async def get_current_user():
    """Placeholder - implement later"""
    return {"message": "Not implemented yet"}
