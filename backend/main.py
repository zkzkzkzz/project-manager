from fastapi import APIRouter, FastAPI

from backend.core.settings import settings
from backend.routes import auth, documents, projects, users

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",  # Add version
    description="Project Management API",
)

# Create API v1 router
api_v1 = APIRouter(prefix=settings.API_V1_STR)  # "/api/v1"

# all routers under v1
api_v1.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_v1.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_v1.include_router(users.router, prefix="/users", tags=["Users"])
api_v1.include_router(documents.router, prefix="/documents", tags=["Documents"])

# Mount v1 API
app.include_router(api_v1)


# Root endpoints (outside of API versioning)
@app.get("/")
async def read_root():
    return {"message": "fast api working"}


@app.get("/ping")
async def get_ping():
    return {"message": "pong"}
