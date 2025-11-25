# src/api/dependencies.py
"""
API Dependencies using Annotated types for clean dependency injection.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from core.dependencies import get_s3_store
from core.s3_utils import S3Store
from src.core.security import get_current_user_from_token
from src.db.database import get_db
from src.db.models import User
from src.repositories.document_repository import DocumentRepository
from src.repositories.project_repository import ProjectRepository
from src.repositories.user_repository import UserRepository
from src.services.document_service import DocumentService
from src.services.project_service import ProjectService
from src.services.user_service import UserService


# ========== Base Dependencies ==========
def get_session() -> Session:
    """Get database session"""
    return next(get_db())


# ========== Repository Dependencies ==========
def get_user_repository(session: Session = Depends(get_session)) -> UserRepository:
    """Get user repository instance"""
    return UserRepository(session)


def get_project_repository(session: Session = Depends(get_session)) -> ProjectRepository:
    """Get project repository instance"""
    return ProjectRepository(session)


def get_document_repository(session: Session = Depends(get_session)) -> DocumentRepository:
    """Get document repository instance"""
    return DocumentRepository(session)


# ========== Service Dependencies ==========
def get_user_service(repository: UserRepository = Depends(get_user_repository)) -> UserService:
    """Get user service instance"""
    return UserService(repository)


def get_project_service(
    project_repo: ProjectRepository = Depends(get_project_repository),
    user_repo: UserRepository = Depends(get_user_repository),
) -> ProjectService:
    """Get project service instance"""
    return ProjectService(project_repo, user_repo)


def get_document_service(
    document_repo: DocumentRepository = Depends(get_document_repository),
    project_repo: ProjectRepository = Depends(get_project_repository),
    s3_store: S3Store = Depends(get_s3_store),
) -> DocumentService:
    """Get document service instance"""
    return DocumentService(document_repo, project_repo, s3_store)


# ========== Clean Annotated Type Aliases ==========
# These are the CLEAN dependencies your manager wants!
SessionDep = Annotated[Session, Depends(get_session)]
S3StoreDep = Annotated[S3Store, Depends(get_s3_store)]

# Repository Dependencies
UserRepoDep = Annotated[UserRepository, Depends(get_user_repository)]
ProjectRepoDep = Annotated[ProjectRepository, Depends(get_project_repository)]
DocumentRepoDep = Annotated[DocumentRepository, Depends(get_document_repository)]

# Service Dependencies
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
ProjectServiceDep = Annotated[ProjectService, Depends(get_project_service)]
DocumentServiceDep = Annotated[DocumentService, Depends(get_document_service)]

# Authentication Dependencies
CurrentUserDep = Annotated[User, Depends(get_current_user_from_token)]
