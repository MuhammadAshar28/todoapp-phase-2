from sqlmodel import SQLModel, Field, Column
from typing import Optional, TYPE_CHECKING
import uuid
from datetime import datetime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import DateTime


class TaskBase(SQLModel):
    """
    Base class containing shared attributes for Task model.
    """
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_completed: bool = Field(default=False)


class Task(TaskBase, table=True):
    """
    Task model representing a todo item in the database.

    Attributes:
        id: Unique identifier for the task (UUID)
        user_id: Identifier of the user who owns the task (UUID)
        title: Task title (required, 1-255 characters)
        description: Optional task description (up to 1000 characters)
        is_completed: Boolean flag indicating completion status
        created_at: Timestamp when the task was created
        updated_at: Timestamp when the task was last updated
    """
    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(UUID(as_uuid=True), primary_key=True, nullable=False)
    )
    user_id: uuid.UUID = Field(
        sa_column=Column(UUID(as_uuid=True), nullable=False, index=True)
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    )


class TaskUpdate(SQLModel):
    """
    Schema for updating task attributes.
    All fields are optional to allow partial updates.
    """
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_completed: Optional[bool] = None


class TaskCreate(TaskBase):
    """
    Schema for creating a new task.
    Inherits required fields from TaskBase.
    """
    pass  # All required fields are inherited from TaskBase