# src/main.py
"""
New main application file.
"""

from fastapi import FastAPI

from src.api.exception_handlers import EXCEPTION_HANDLERS
from src.api.v1.router import api_router as v1_router
from src.core.settings import settings

app = FastAPI(title=settings.PROJECT_NAME, version="1.0.0")

# Register exception handlers
for exc_class, handler in EXCEPTION_HANDLERS.items():
    app.add_exception_handler(exc_class, handler)

# Include API routers
app.include_router(v1_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Project Manager API", "version": "1.0.0", "docs": "/docs"}
