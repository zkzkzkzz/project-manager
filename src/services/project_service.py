# src/services/project_service.py
"""
Project Service Layer - Business Logic Only.
"""

from src.exceptions import ProjectNotFoundException, UnauthorizedException, ValidationException
from src.repositories.project_repository import ProjectRepository
from src.repositories.user_repository import UserRepository
from src.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate


class ProjectService:
    """
    Service handling all project business logic.
    This is the ONLY place where project business rules live.
    """

    def __init__(self, project_repository: ProjectRepository, user_repository: UserRepository):
        """
        Initialize with required repositories.
        Service never creates its own dependencies!
        """
        self.project_repo = project_repository
        self.user_repo = user_repository

    def create_project(self, project_data: ProjectCreate, user_id: int) -> ProjectOut:
        """
        Create a new project for the user.

        Business Rules:
        - User must exist
        - Project name must be unique per user (optional rule)
        """
        # Create project in database
        project = self.project_repo.create(
            name=project_data.name, description=project_data.description, owner_id=user_id
        )

        # Commit transaction
        self.project_repo.commit()
        self.project_repo.refresh(project)

        # Return DTO
        return ProjectOut.model_validate(project)

    def get_project(self, project_id: int, user_id: int) -> ProjectOut:
        """
        Get a specific project if user has access.

        Business Rules:
        - Project must exist
        - User must be owner or participant
        """
        # Get project from database
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        # Check authorization
        if not self.project_repo.is_user_authorized(project_id, user_id):
            raise UnauthorizedException(f"User {user_id} cannot access project {project_id}")

        # Return DTO
        return ProjectOut.model_validate(project)

    def list_user_projects(self, user_id: int) -> list[ProjectOut]:
        """
        List all projects where user is owner or participant.

        Business Rules:
        - Returns empty list if no projects
        - Includes both owned and participated projects
        """
        projects = self.project_repo.get_user_projects(user_id)
        return [ProjectOut.model_validate(p) for p in projects]

    def update_project(self, project_id: int, project_data: ProjectUpdate, user_id: int) -> ProjectOut:
        """
        Update project details.

        Business Rules:
        - Project must exist
        - Only owner can update
        - Partial updates supported
        """
        # Get project
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        # Check ownership
        if project.owner_id != user_id:
            raise UnauthorizedException("Only project owner can update project")

        # Update only provided fields
        update_data = project_data.model_dump(exclude_unset=True)
        if update_data:
            project = self.project_repo.update(project, **update_data)
            self.project_repo.commit()
            self.project_repo.refresh(project)

        # Return updated DTO
        return ProjectOut.model_validate(project)

    def delete_project(self, project_id: int, user_id: int) -> None:
        """
        Delete a project and all its resources.

        Business Rules:
        - Project must exist
        - Only owner can delete
        - Cascades to documents and participants (handled by DB)
        """
        # Get project
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        # Check ownership
        if project.owner_id != user_id:
            raise UnauthorizedException("Only project owner can delete project")

        # Delete project (cascades handled by database)
        self.project_repo.delete(project)
        self.project_repo.commit()

    def add_participant(self, project_id: int, user_login: str, requesting_user_id: int) -> None:
        """
        Add a user as participant to project.

        Business Rules:
        - Project must exist
        - Only owner can add participants
        - User to add must exist
        - Cannot add same user twice
        """
        # Get project
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        # Check ownership
        if project.owner_id != requesting_user_id:
            raise UnauthorizedException("Only project owner can add participants")

        # Find user to add
        user_to_add = self.user_repo.find_by_login(user_login)
        if not user_to_add:
            raise ValidationException(f"User '{user_login}' not found")

        # Check if already participant
        if self.project_repo.is_user_authorized(project_id, user_to_add.id):
            raise ValidationException(f"User '{user_login}' already has access to project")

        # Add participant
        self.project_repo.add_participant(project_id, user_to_add.id)
        self.project_repo.commit()
