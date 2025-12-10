# backend/schemas/document.py
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentBase(BaseModel):
    """Base document fields"""

    file_name: str
    file_type: Optional[str] = None


class DocumentOut(DocumentBase):
    id: int
    project_id: int
    s3_key: str
    uploader_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentList(BaseModel):
    """For listing documents with download URLs"""

    id: int
    file_name: str
    file_type: Optional[str]
    created_at: datetime
    download_url: str
