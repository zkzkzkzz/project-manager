# src/api/v1/endpoints/projects.py
"""
Project API Endpoints - HTTP Layer Only.
"""

from fastapi import APIRouter, status

from src.api.dependencies import CurrentUserDep, ProjectServiceDep
from src.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter()


@router.post(
    "/",
    response_model=ProjectOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create new project",
    description="Create a new project for the authenticated user",
)
async def create_project(
    project_data: ProjectCreate,
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    Create a new project.

    The authenticated user becomes the project owner.
    """
    return service.create_project(project_data, current_user.id)


@router.get(
    "/",
    response_model=list[ProjectOut],
    summary="List user projects",
    description="Get all projects where user is owner or participant",
)
async def list_projects(
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    List all projects accessible to the current user.

    Returns projects where user is either owner or participant.
    """
    return service.list_user_projects(current_user.id)


@router.get(
    "/{project_id}",
    response_model=ProjectOut,
    summary="Get project details",
    description="Get details of a specific project",
)
async def get_project(
    project_id: int,
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    Get project by ID.

    User must be owner or participant to access project.
    """
    return service.get_project(project_id, current_user.id)


@router.patch(
    "/{project_id}",
    response_model=ProjectOut,
    summary="Update project",
    description="Update project details (owner only)",
)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    Update project details.

    Only project owner can update.
    Supports partial updates (only provided fields are updated).
    """
    return service.update_project(project_id, project_data, current_user.id)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete project",
    description="Delete project and all associated resources (owner only)",
)
async def delete_project(
    project_id: int,
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    Delete project.

    Only project owner can delete.
    This will also delete all documents and remove all participants.
    """
    service.delete_project(project_id, current_user.id)
    return None  # 204 No Content


@router.post(
    "/{project_id}/participants",
    status_code=status.HTTP_201_CREATED,
    summary="Add participant",
    description="Add a user as participant to project (owner only)",
)
async def add_participant(
    project_id: int,
    user_login: str,
    service: ProjectServiceDep,
    current_user: CurrentUserDep,
):
    """
    Add a participant to project.

    Only project owner can add participants.
    """
    service.add_participant(project_id, user_login, current_user.id)
    return {"message": f"User '{user_login}' added to project"}
