"""
Project schemas.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ProjectBase(BaseModel):
    """Base project fields"""

    name: str
    description: str


class ProjectCreate(ProjectBase):
    """Schema for creating a project"""

    model_config = ConfigDict(extra="forbid")


class ProjectUpdate(BaseModel):
    """
    Schema for updating a project.
    All fields optional for partial updates.
    """

    name: str | None = None
    description: str | None = None

    model_config = ConfigDict(extra="forbid")


class ProjectOut(ProjectBase):
    """Schema for project responses"""

    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ParticipantOut(BaseModel):
    """Schema for participant response"""

    user_id: int
    project_id: int
    role: str
    user_login: str  # For convenience

    model_config = ConfigDict(from_attributes=True)
