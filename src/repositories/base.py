# src/repositories/base.py
"""
Base repository with common database operations.
All repositories inherit from this.
"""

from typing import Generic, Type, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Base repository providing common database operations"""

    def __init__(self, model: Type[ModelType], session: Session):
        self.model = model
        self.session = session

    def get(self, record_id: int) -> ModelType | None:
        """Get single record by ID"""
        return self.session.get(self.model, record_id)

    def get_all(self) -> list[ModelType]:
        """Get all records"""
        stmt = select(self.model)
        return list(self.session.execute(stmt).scalars().all())

    def create(self, **kwargs) -> ModelType:
        """Create new record"""
        instance = self.model(**kwargs)
        self.session.add(instance)
        return instance

    def update(self, instance: ModelType, **kwargs) -> ModelType:
        """Update existing record"""
        for key, value in kwargs.items():
            setattr(instance, key, value)
        self.session.add(instance)
        return instance

    def delete(self, instance: ModelType) -> None:
        """Delete record"""
        self.session.delete(instance)

    def commit(self) -> None:
        """Commit transaction"""
        self.session.commit()

    def rollback(self) -> None:
        """Rollback transaction"""
        self.session.rollback()

    def refresh(self, instance: ModelType) -> None:
        """Refresh instance from database"""
        self.session.refresh(instance)
