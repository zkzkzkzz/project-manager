# src/services/document_service.py
"""
Document Service Layer - Business Logic for file management.
Handles S3 operations and database records together.
"""

import logging

from fastapi import UploadFile

from core.s3_utils import S3Store
from src.exceptions import (
    DocumentNotFoundException,
    UnauthorizedException,
    ValidationException,
)
from src.repositories.document_repository import DocumentRepository
from src.repositories.project_repository import ProjectRepository
from src.schemas.document import DocumentList, DocumentOut

logger = logging.getLogger(__name__)


class DocumentService:
    """
    Service handling document/file business logic.
    Coordinates between S3 storage and database.
    """

    def __init__(
        self, document_repository: DocumentRepository, project_repository: ProjectRepository, s3_store: S3Store
    ):
        """
        Initialize with required dependencies.
        Service needs both repositories and S3 access.
        """
        self.document_repo = document_repository
        self.project_repo = project_repository
        self.s3 = s3_store

    def upload_document(self, file: UploadFile, project_id: int, user_id: int) -> DocumentOut:
        """
        Upload a document to a project.

        Business Rules:
        - Project must exist
        - User must have access to project
        - File is stored in S3 first, then DB record created
        - If S3 fails, no DB record is created
        - If DB fails, S3 file is deleted (rollback)
        """
        # Verify project exists and user has access
        if not self.project_repo.is_user_authorized(project_id, user_id):
            raise UnauthorizedException(f"User cannot upload to project {project_id}")

        # Check file size (example: max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if file.size and file.size > max_size:
            raise ValidationException("File size exceeds maximum of 10MB")

        # Upload to S3 first
        try:
            s3_key = self.s3.upload(file, project_id)
        except Exception as e:
            raise ValidationException(f"Failed to upload file: {str(e)}")

        # Create database record
        try:
            document = self.document_repo.create(
                project_id=project_id,
                file_name=file.filename or "unnamed",
                file_type=file.content_type,
                s3_key=s3_key,
                uploader_id=user_id,
            )
            self.document_repo.commit()
            self.document_repo.refresh(document)

            return DocumentOut.model_validate(document)

        except Exception as e:
            # Rollback: delete S3 file if DB fails
            try:
                self.s3.delete(s3_key)
            except Exception as cleanup_error:
                logger.warning(
                    "Failed to delete S3 object %s after DB error: %s",
                    s3_key,
                    cleanup_error,
                )
            raise ValidationException(f"Failed to save document record: {e}") from e

    def list_project_documents(self, project_id: int, user_id: int) -> list[DocumentList]:
        """
        List all documents in a project.

        Business Rules:
        - User must have access to project
        - Returns documents with presigned download URLs
        """
        # Verify access
        if not self.project_repo.is_user_authorized(project_id, user_id):
            raise UnauthorizedException(f"User cannot access project {project_id}")

        # Get documents
        documents = self.document_repo.get_by_project(project_id)

        # Create response with download URLs
        result = []
        for doc in documents:
            download_url = self.s3.presign(doc.s3_key)
            result.append(
                DocumentList(
                    id=doc.id,
                    file_name=doc.file_name,
                    file_type=doc.file_type,
                    created_at=doc.created_at,
                    download_url=download_url,
                )
            )

        return result

    def get_document(self, document_id: int, user_id: int) -> DocumentOut:
        """
        Get specific document details.

        Business Rules:
        - Document must exist
        - User must have access to document's project
        """
        # Check authorization
        if not self.document_repo.is_user_authorized_for_document(document_id, user_id):
            raise DocumentNotFoundException(document_id)

        document = self.document_repo.get(document_id)
        if not document:
            raise DocumentNotFoundException(document_id)

        return DocumentOut.model_validate(document)

    def get_download_url(self, document_id: int, user_id: int, expires_in: int = 3600) -> str:
        """
        Get presigned download URL for a document.

        Business Rules:
        - User must have access to document's project
        - URL expires after specified time (default 1 hour)
        """
        # Check authorization
        if not self.document_repo.is_user_authorized_for_document(document_id, user_id):
            raise DocumentNotFoundException(document_id)

        document = self.document_repo.get(document_id)
        if not document:
            raise DocumentNotFoundException(document_id)

        return self.s3.presign(document.s3_key, expires_in)

    def delete_document(self, document_id: int, user_id: int) -> None:
        """
        Delete a document from both S3 and database.

        Business Rules:
        - Document must exist
        - User must be project owner or document uploader
        - S3 deletion is attempted first
        - If S3 fails, operation is aborted
        """
        document, project = self.document_repo.get_document_with_project(document_id)

        if not document or not project:
            raise DocumentNotFoundException(document_id)

        # Check authorization: must be project owner or uploader
        if project.owner_id != user_id and document.uploader_id != user_id:
            raise UnauthorizedException("Only project owner or uploader can delete document")

        # Delete from S3 first
        try:
            self.s3.delete(document.s3_key)
        except Exception as e:
            raise ValidationException(f"Failed to delete file from storage: {str(e)}")

        # Delete from database
        self.document_repo.delete(document)
        self.document_repo.commit()

    def delete_project_documents(self, project_id: int) -> int:
        """
        Delete all documents for a project.
        Used internally when project is deleted.

        Returns count of deleted documents.
        """
        documents = self.document_repo.get_by_project(project_id)

        # Delete each from S3
        for doc in documents:
            try:
                self.s3.delete(doc.s3_key)
            except Exception as delete_error:
                logger.warning(
                    "Failed to delete S3 object %s for project %s: %s",
                    doc.s3_key,
                    project_id,
                    delete_error,
                )

        # Delete from database
        count = self.document_repo.delete_by_project(project_id)
        self.document_repo.commit()

        return count
