# src/repositories/project_repository.py
"""
Project-specific database operations.
"""

from sqlalchemy import or_, select

from src.db.models import Project, ProjectParticipant
from src.repositories.base import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """Repository for Project database operations"""

    def __init__(self, session):
        super().__init__(Project, session)

    def get_user_projects(self, user_id: int) -> list[Project]:
        """Get all projects where user is owner or participant"""
        stmt = (
            select(Project)
            .outerjoin(ProjectParticipant)
            .where(or_(Project.owner_id == user_id, ProjectParticipant.user_id == user_id))
            .distinct()
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def is_user_authorized(self, project_id: int, user_id: int) -> bool:
        """Check if user has access to project"""
        project = self.get(project_id)
        if not project:
            return False

        # Check if owner
        if project.owner_id == user_id:
            return True

        # Check if participant
        stmt = select(ProjectParticipant).where(
            ProjectParticipant.project_id == project_id, ProjectParticipant.user_id == user_id
        )
        result = self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
