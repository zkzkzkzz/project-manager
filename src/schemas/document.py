# src/schemas/document.py
"""
Document schemas with updated syntax.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentBase(BaseModel):
    """Base document fields"""

    file_name: str
    file_type: str | None = None  # Changed from Optional[str]


class DocumentCreate(DocumentBase):
    """Schema for document creation"""

    project_id: int

    model_config = ConfigDict(extra="forbid")


class DocumentOut(DocumentBase):
    """Schema for document responses"""

    id: int
    project_id: int
    s3_key: str
    uploader_id: int | None = None  # Changed from Optional[int]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentList(BaseModel):
    """Schema for document list with download URLs"""

    id: int
    file_name: str
    file_type: str | None = None
    created_at: datetime
    download_url: str
