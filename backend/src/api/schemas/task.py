from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid
from enum import Enum


class TaskStatusFilter(str, Enum):
    """Enum for task status filter options."""
    ALL = "all"
    COMPLETED = "completed"
    INCOMPLETE = "incomplete"


class TaskCreate(BaseModel):
    """
    Schema for creating a new task.

    Attributes:
        title: Task title (required, 1-255 characters)
        description: Optional task description (up to 1000 characters)
        is_completed: Boolean flag indicating completion status (optional, default False)
    """
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_completed: Optional[bool] = Field(default=False)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "is_completed": False
            }
        }


class TaskUpdate(BaseModel):
    """
    Schema for updating a task (partial updates allowed).

    Attributes:
        title: Task title (optional, 1-255 characters if provided)
        description: Optional task description (up to 1000 characters)
        is_completed: Boolean flag for completion status (optional)
    """
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_completed: Optional[bool] = None

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Updated task title",
                "is_completed": True
            }
        }


class TaskResponse(BaseModel):
    """
    Schema for task response.

    Attributes:
        id: Unique identifier for the task
        user_id: Identifier of the user who owns the task
        title: Task title
        description: Optional task description
        is_completed: Boolean flag indicating completion status
        created_at: Timestamp when the task was created
        updated_at: Timestamp when the task was last updated
    """
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "123e4567-e89b-12d3-a456-426614174001",
                "title": "Buy groceries",
                "description": "Milk, eggs, bread",
                "is_completed": False,
                "created_at": "2023-01-01T00:00:00Z",
                "updated_at": "2023-01-01T00:00:00Z"
            }
        }


class TaskListResponse(BaseModel):
    """
    Schema for paginated task list response.

    Attributes:
        items: List of tasks
        total: Total number of tasks matching the query
        page: Current page number (1-based)
        page_size: Number of items per page
        total_pages: Total number of pages
    """
    items: List[TaskResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TaskToggleResponse(BaseModel):
    """
    Schema for task completion toggle response.

    Attributes:
        id: Unique identifier for the task
        user_id: Identifier of the user who owns the task
        title: Task title
        description: Optional task description
        is_completed: New completion status after toggle
        created_at: Timestamp when the task was created
        updated_at: Timestamp when the task was last updated
    """
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True