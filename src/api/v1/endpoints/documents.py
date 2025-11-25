# src/api/v1/endpoints/documents.py
"""
Document endpoints - placeholder for now.
"""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def list_documents():
    """Placeholder - implement later"""
    return {"message": "Not implemented yet"}
