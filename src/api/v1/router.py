# src/api/v1/router.py
"""
Combines all v1 endpoints.
"""

from fastapi import APIRouter

from src.api.v1.endpoints import auth, documents, projects, users

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
