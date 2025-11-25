# src/db/models.py
"""
SQLAlchemy 2.0 style models.
Uses Mapped[] instead of Column().
"""

from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import TimestampedModel


class User(TimestampedModel):
    """User model - inherits id, created_at, updated_at"""

    __tablename__ = "users"

    # Columns
    login: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    projects: Mapped[list["Project"]] = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    uploaded_documents: Mapped[list["Document"]] = relationship(
        "Document", back_populates="uploader", foreign_keys="Document.uploader_id"
    )
    participations: Mapped[list["ProjectParticipant"]] = relationship(
        "ProjectParticipant", back_populates="user", cascade="all, delete-orphan"
    )


class Project(TimestampedModel):
    """Project model - inherits id, created_at, updated_at"""

    __tablename__ = "projects"

    # Columns
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="projects")
    documents: Mapped[list["Document"]] = relationship(
        "Document", back_populates="project", cascade="all, delete-orphan"
    )
    participants: Mapped[list["ProjectParticipant"]] = relationship(
        "ProjectParticipant", back_populates="project", cascade="all, delete-orphan"
    )


class Document(TimestampedModel):
    """Document model - inherits id, created_at, updated_at"""

    __tablename__ = "documents"

    # Columns
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    s3_key: Mapped[str] = mapped_column(String(1024), unique=True, nullable=False)
    file_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    uploader_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    project: Mapped["Project"] = relationship("Project", back_populates="documents")
    uploader: Mapped["User"] = relationship("User", back_populates="uploaded_documents")


class ProjectParticipant(TimestampedModel):
    """Many-to-many relationship between User and Project"""

    __tablename__ = "project_participants"

    # Composite primary key
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="participant")

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="participations")
    project: Mapped["Project"] = relationship("Project", back_populates="participants")
