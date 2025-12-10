"""Document management endpoints."""

from fastapi import APIRouter, Depends, File, UploadFile, status

from src.api.dependencies import CurrentUserDep, DocumentServiceDep
from src.schemas.document import DocumentList, DocumentOut

router = APIRouter()


@router.post(
    "/{project_id}/upload",
    response_model=DocumentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Upload document to project",
)
async def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    service: DocumentServiceDep = Depends(),
    current_user: CurrentUserDep = Depends(),
):
    """Upload a file to a project."""
    return service.upload_document(file, project_id, current_user.id)


@router.get(
    "/project/{project_id}",
    response_model=list[DocumentList],
    summary="List project documents",
)
async def list_project_documents(
    project_id: int,
    service: DocumentServiceDep,
    current_user: CurrentUserDep,
):
    """List all documents in a project."""
    return service.list_project_documents(project_id, current_user.id)


@router.get(
    "/{document_id}",
    response_model=DocumentOut,
    summary="Get document details",
)
async def get_document(
    document_id: int,
    service: DocumentServiceDep,
    current_user: CurrentUserDep,
):
    """Get document details."""
    return service.get_document(document_id, current_user.id)


@router.get(
    "/{document_id}/download",
    summary="Get download URL",
)
async def get_download_url(
    document_id: int,
    expires_in: int = 3600,
    service: DocumentServiceDep = Depends(),
    current_user: CurrentUserDep = Depends(),
):
    """Get presigned download URL."""
    url = service.get_download_url(document_id, current_user.id, expires_in)
    return {"download_url": url}


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete document",
)
async def delete_document(
    document_id: int,
    service: DocumentServiceDep,
    current_user: CurrentUserDep,
):
    """Delete a document."""
    service.delete_document(document_id, current_user.id)
