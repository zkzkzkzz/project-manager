# src/repositories/document_repository.py
"""
Document-specific database operations.
This is where Document database queries happen.
"""

from sqlalchemy import and_, select

from src.db.models import Document, Project
from src.repositories.base import BaseRepository


class DocumentRepository(BaseRepository[Document]):
    """Repository for Document database operations"""

    def __init__(self, session):
        super().__init__(Document, session)

    def get_by_project(self, project_id: int) -> list[Document]:
        """Get all documents for a specific project"""
        stmt = select(Document).where(Document.project_id == project_id)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_by_s3_key(self, s3_key: str) -> Document | None:
        """Find document by S3 key"""
        stmt = select(Document).where(Document.s3_key == s3_key)
        result = self.session.execute(stmt)
        return result.scalar_one_or_none()

    def exists_by_filename_in_project(self, project_id: int, filename: str) -> bool:
        """Check if a document with the same filename exists in project"""
        stmt = select(Document.id).where(and_(Document.project_id == project_id, Document.file_name == filename))
        result = self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    def get_document_with_project(self, document_id: int) -> tuple[Document | None, Project | None]:
        """
        Get document with its associated project in one query.
        Returns tuple of (document, project) or (None, None)
        """
        stmt = (
            select(Document, Project).join(Project, Document.project_id == Project.id).where(Document.id == document_id)
        )
        result = self.session.execute(stmt).first()

        if result:
            return result.Document, result.Project
        return None, None

    def is_user_authorized_for_document(self, document_id: int, user_id: int) -> bool:
        """
        Check if user has access to document through project ownership or participation.
        This is a convenience method that checks project authorization.
        """
        document, project = self.get_document_with_project(document_id)

        if not document or not project:
            return False

        # Check if user is project owner
        if project.owner_id == user_id:
            return True

        # Check if user is participant (would need to join with ProjectParticipant)
        from src.db.models import ProjectParticipant

        stmt = select(ProjectParticipant).where(
            and_(ProjectParticipant.project_id == project.id, ProjectParticipant.user_id == user_id)
        )
        result = self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    def count_by_project(self, project_id: int) -> int:
        """Count total documents in a project"""
        stmt = select(Document).where(Document.project_id == project_id)
        result = self.session.execute(stmt)
        return len(result.scalars().all())

    def get_total_size_by_project(self, project_id: int) -> int:
        """
        Get total size of all documents in project.
        Note: This would require storing file_size in DB.
        For now returns document count.
        """
        # TODO: Add file_size column to Document model if needed
        return self.count_by_project(project_id)

    def delete_by_project(self, project_id: int) -> int:
        """
        Delete all documents for a project.
        Returns count of deleted documents.
        Note: This doesn't delete S3 files - service layer handles that!
        """
        documents = self.get_by_project(project_id)
        count = len(documents)

        for doc in documents:
            self.session.delete(doc)

        return count
