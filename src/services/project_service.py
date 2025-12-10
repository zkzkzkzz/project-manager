"""
Project Service Layer.
"""

from src.exceptions import ProjectNotFoundException, UnauthorizedException, ValidationException
from src.repositories.project_repository import ProjectRepository
from src.repositories.user_repository import UserRepository
from src.schemas.project import ParticipantOut, ProjectCreate, ProjectOut, ProjectUpdate


class ProjectService:
    """
    Service handling all project business logic.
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
        """

        project = self.project_repo.create(
            name=project_data.name, description=project_data.description, owner_id=user_id
        )

        self.project_repo.commit()
        self.project_repo.refresh(project)

        return ProjectOut.model_validate(project)

    def get_project(self, project_id: int, user_id: int) -> ProjectOut:
        """
        Get a specific project if user has access.
        """
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        if not self.project_repo.is_user_authorized(project_id, user_id):
            raise UnauthorizedException(f"User {user_id} cannot access project {project_id}")

        return ProjectOut.model_validate(project)

    def list_user_projects(self, user_id: int) -> list[ProjectOut]:
        """
        List all projects where user is owner or participant.
        """
        projects = self.project_repo.get_user_projects(user_id)
        return [ProjectOut.model_validate(p) for p in projects]

    def update_project(self, project_id: int, project_data: ProjectUpdate, user_id: int) -> ProjectOut:
        """
        Update project details.
        """
        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        if project.owner_id != user_id:
            raise UnauthorizedException("Only project owner can update project")

        update_data = project_data.model_dump(exclude_unset=True)
        if update_data:
            project = self.project_repo.update(project, **update_data)
            self.project_repo.commit()
            self.project_repo.refresh(project)

        return ProjectOut.model_validate(project)

    def delete_project(self, project_id: int, user_id: int) -> None:
        """
        Delete a project and all its resources.

        """

        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        if project.owner_id != user_id:
            raise UnauthorizedException("Only project owner can delete project")

        self.project_repo.delete(project)
        self.project_repo.commit()

    def add_participant(self, project_id: int, user_login: str, requesting_user_id: int) -> ParticipantOut:
        """
        Add a user as participant to project.
        Returns the created participant object.
        """

        project = self.project_repo.get(project_id)
        if not project:
            raise ProjectNotFoundException(project_id)

        if project.owner_id != requesting_user_id:
            raise UnauthorizedException("Only project owner can add participants")

        user_to_add = self.user_repo.find_by_login(user_login)
        if not user_to_add:
            raise ValidationException(f"User '{user_login}' not found")

        if self.project_repo.is_user_authorized(project_id, user_to_add.id):
            raise ValidationException(f"User '{user_login}' already has access to project")

        participant = self.project_repo.add_participant(project_id, user_to_add.id)
        self.project_repo.commit()

        return ParticipantOut(
            user_id=participant.user_id,
            project_id=participant.project_id,
            role=participant.role,
            user_login=user_to_add.login,
        )
