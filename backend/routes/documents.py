import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

import backend.db.models as db_models
from backend.core.dependencies import get_s3_store

# Import S3Store and dependency
from backend.core.s3_utils import S3Store
from backend.core.security import get_current_user
from backend.db.database import get_db
from backend.routes.projects import verify_project_access

# Import from schemas, not models
from backend.schemas import DocumentOut

router = APIRouter(tags=["Documents"])
logger = logging.getLogger(__name__)  # Add logger


@router.get(
    "/documents/{document_id}/download",
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    summary="Download a document via presigned URL",
)
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_user),
    s3_store: S3Store = Depends(get_s3_store),  # Inject S3Store
) -> RedirectResponse:
    """Generate presigned URL and redirect to download document"""

    doc = db.query(db_models.Document).filter_by(id=document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    verify_project_access(db, doc.project_id, current_user.id)

    # presign now raises exception instead of returning None
    try:
        url = s3_store.presign(doc.s3_key)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to generate presigned URL for document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not generate download URL",
        )

    return RedirectResponse(url=url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_user),
    s3_store: S3Store = Depends(get_s3_store),  # Inject S3Store
):
    """Delete a document from S3 and database"""

    doc = db.query(db_models.Document).filter_by(id=document_id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    is_project_owner = doc.project.owner_id == current_user.id
    is_document_uploader = doc.uploader_id == current_user.id

    if not (is_project_owner or is_document_uploader):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this document.",
        )

    s3_key_to_delete = doc.s3_key

    # s3_store.delete now raises exception on failure
    try:
        s3_store.delete(s3_key_to_delete)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete S3 key {s3_key_to_delete}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete file from storage. Document metadata not deleted.",
        )

    try:
        db.delete(doc)
        db.commit()
        logger.info(f"Successfully deleted document {document_id} and S3 key {s3_key_to_delete}")

    except Exception as e:
        logger.error(
            f"S3 key {s3_key_to_delete} was deleted, "
            f"but failed to delete database record for document ID {doc.id}. Error: {e}"
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="File successfully deleted from storage, but an error occurred removing its database record.",
        )


@router.put(
    "/documents/{document_id}",
    response_model=DocumentOut,
    status_code=status.HTTP_200_OK,
    summary="Replace an existing document",
)
def update_document(
    document_id: int,
    file: UploadFile = File(..., description="New file to replace existing"),
    db: Session = Depends(get_db),
    current_user: db_models.User = Depends(get_current_user),
    s3_store: S3Store = Depends(get_s3_store),
) -> DocumentOut:
    """Replace an existing document with a new file"""

    doc = db.query(db_models.Document).filter_by(id=document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    old_s3_key = doc.s3_key

    verify_project_access(db, doc.project_id, current_user.id)

    new_filename = file.filename or "unnamed"

    try:
        new_key = s3_store.upload(file, doc.project_id)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload new file for document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"S3 upload failed: {str(e)}",
        )

    # Delete old file after successful upload of new one
    try:
        s3_store.delete(old_s3_key)
    except Exception as e:
        # Log but don't fail - new file is already uploaded
        logger.warning(f"Failed to delete old S3 key {old_s3_key}: {e}")

    doc.file_name = new_filename
    doc.s3_key = new_key
    doc.file_type = file.content_type
    db.add(doc)
    db.commit()
    db.refresh(doc)

    response_data = DocumentOut.model_validate(doc)
    return response_data
