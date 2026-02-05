from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from uuid import UUID
from sqlmodel import Session, select
from datetime import datetime

from ...models.task import Task, TaskUpdate
from ...models.database import get_session
from ...api.schemas.task import TaskCreate, TaskResponse, TaskListResponse
from ...api.schemas.errors import create_error_response
from ...auth.dependencies import get_current_user_id
from ...auth.utils import validate_user_access


router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskService:
    """
    Service class for handling task-related business logic.

    Methods:
        create_task: Create a new task
        get_tasks: Get a list of tasks for a user
        get_task: Get a specific task
        update_task: Update a task
        delete_task: Delete a task
        toggle_completion: Toggle task completion status
    """

    @staticmethod
    def create_task(*, session: Session, user_id: UUID, task_data: TaskCreate) -> Task:
        """
        Create a new task for a user.

        Args:
            session: Database session
            user_id: ID of the user creating the task
            task_data: Task creation data

        Returns:
            Task: The created task
        """
        # Validate title is not empty
        if not task_data.title or len(task_data.title.strip()) == 0:
            raise HTTPException(status_code=400, detail="Title is required and cannot be empty")

        # Create the task
        db_task = Task(
            user_id=user_id,
            title=task_data.title.strip(),
            description=task_data.description,
            is_completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        # Add to session and commit
        session.add(db_task)
        session.commit()
        session.refresh(db_task)

        return db_task

    @staticmethod
    def get_tasks(
        *,
        session: Session,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20
    ) -> TaskListResponse:
        """
        Get a paginated list of tasks for a user.

        Args:
            session: Database session
            user_id: ID of the user whose tasks to retrieve
            page: Page number (1-based)
            page_size: Number of items per page

        Returns:
            TaskListResponse: Paginated response with tasks
        """
        # Validate pagination parameters
        if page < 1:
            page = 1
        if page_size < 1:
            page_size = 1
        elif page_size > 100:
            page_size = 100

        # Calculate offset
        offset = (page - 1) * page_size

        # Build query with user_id filter
        query = select(Task).where(Task.user_id == user_id)

        # Get total count
        total_count = session.exec(query).all()
        total = len(total_count)

        # Apply pagination
        query = query.offset(offset).limit(page_size).order_by(Task.created_at.desc())
        tasks = session.exec(query).all()

        # Calculate total pages
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0

        # Create response
        response = TaskListResponse(
            items=[TaskResponse.from_orm(task) for task in tasks],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

        return response

    @staticmethod
    def get_task(*, session: Session, user_id: UUID, task_id: UUID) -> Optional[Task]:
        """
        Get a specific task for a user.

        Args:
            session: Database session
            user_id: ID of the user
            task_id: ID of the task to retrieve

        Returns:
            Task: The task if found and owned by the user, None otherwise
        """
        # Query with user_id filter to ensure user isolation
        query = select(Task).where(Task.user_id == user_id, Task.id == task_id)
        task = session.exec(query).first()

        return task

    @staticmethod
    def update_task(
        *,
        session: Session,
        user_id: UUID,
        task_id: UUID,
        task_update: TaskUpdate
    ) -> Optional[Task]:
        """
        Update a task for a user.

        Args:
            session: Database session
            user_id: ID of the user
            task_id: ID of the task to update
            task_update: Update data

        Returns:
            Task: The updated task if found and owned by the user, None otherwise
        """
        # Get the task with user_id filter
        db_task = TaskService.get_task(session=session, user_id=user_id, task_id=task_id)

        if not db_task:
            return None

        # Update fields if provided
        update_data = task_update.dict(exclude_unset=True)

        # Validate title if being updated
        if "title" in update_data:
            if update_data["title"] is not None and len(update_data["title"].strip()) == 0:
                raise HTTPException(status_code=400, detail="Title cannot be empty")

        # Update the task
        for field, value in update_data.items():
            if hasattr(db_task, field):
                setattr(db_task, field, value)

        # Update the updated_at timestamp
        db_task.updated_at = datetime.utcnow()

        # Commit and refresh
        session.add(db_task)
        session.commit()
        session.refresh(db_task)

        return db_task

    @staticmethod
    def delete_task(*, session: Session, user_id: UUID, task_id: UUID) -> bool:
        """
        Delete a task for a user.

        Args:
            session: Database session
            user_id: ID of the user
            task_id: ID of the task to delete

        Returns:
            bool: True if task was found and deleted, False otherwise
        """
        # Get the task with user_id filter
        db_task = TaskService.get_task(session=session, user_id=user_id, task_id=task_id)

        if not db_task:
            return False

        # Delete the task
        session.delete(db_task)
        session.commit()

        return True

    @staticmethod
    def toggle_completion(*, session: Session, user_id: UUID, task_id: UUID) -> Optional[Task]:
        """
        Toggle the completion status of a task.

        Args:
            session: Database session
            user_id: ID of the user
            task_id: ID of the task to update

        Returns:
            Task: The updated task if found and owned by the user, None otherwise
        """
        # Get the task with user_id filter
        db_task = TaskService.get_task(session=session, user_id=user_id, task_id=task_id)

        if not db_task:
            return None

        # Toggle completion status
        db_task.is_completed = not db_task.is_completed
        db_task.updated_at = datetime.utcnow()

        # Commit and refresh
        session.add(db_task)
        session.commit()
        session.refresh(db_task)

        return db_task


@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskResponse:
    """
    Create a new task for the authenticated user.

    Args:
        task_data: Task creation data
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskResponse: The created task
    """
    try:
        # Validate title is not empty
        if not task_data.title or len(task_data.title.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail=create_error_response("VALIDATION_ERROR", "Title is required and cannot be empty").dict()
            )

        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Create the task
        db_task = TaskService.create_task(
            session=session,
            user_id=user_id_uuid,
            task_data=task_data
        )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to create task: {str(e)}").dict()
        )


@router.get("/", response_model=TaskListResponse)
def get_tasks(
    current_user_id: str = Depends(get_current_user_id),
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    session: Session = Depends(get_session)
) -> TaskListResponse:
    """
    Get a list of tasks for the authenticated user with pagination.

    Args:
        current_user_id: ID of the authenticated user (extracted from JWT token)
        page: Page number (1-based)
        page_size: Number of items per page (max 100)
        session: Database session

    Returns:
        TaskListResponse: Paginated response with tasks
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Get tasks with pagination
        response = TaskService.get_tasks(
            session=session,
            user_id=user_id_uuid,
            page=page,
            page_size=page_size
        )

        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to retrieve tasks: {str(e)}").dict()
        )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskResponse:
    """
    Get a specific task for the authenticated user.

    Args:
        task_id: ID of the task to retrieve
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskResponse: The requested task
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Get the task with user_id filter
        db_task = TaskService.get_task(session=session, user_id=user_id_uuid, task_id=task_id)

        if not db_task:
            raise HTTPException(
                status_code=404,
                detail=create_error_response("NOT_FOUND", "Task not found").dict()
            )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to retrieve task: {str(e)}").dict()
        )


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskResponse:
    """
    Update a task for the authenticated user (full update).

    Args:
        task_id: ID of the task to update
        task_update: Update data
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskResponse: The updated task
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Update the task
        db_task = TaskService.update_task(
            session=session,
            user_id=user_id_uuid,
            task_id=task_id,
            task_update=task_update
        )

        if not db_task:
            raise HTTPException(
                status_code=404,
                detail=create_error_response("NOT_FOUND", "Task not found").dict()
            )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to update task: {str(e)}").dict()
        )


@router.patch("/{task_id}", response_model=TaskResponse)
def partial_update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskResponse:
    """
    Update a task for the authenticated user (partial update).

    Args:
        task_id: ID of the task to update
        task_update: Update data (only specified fields will be updated)
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskResponse: The updated task
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Update the task
        db_task = TaskService.update_task(
            session=session,
            user_id=user_id_uuid,
            task_id=task_id,
            task_update=task_update
        )

        if not db_task:
            raise HTTPException(
                status_code=404,
                detail=create_error_response("NOT_FOUND", "Task not found").dict()
            )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to update task: {str(e)}").dict()
        )


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: UUID,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> None:
    """
    Delete a task for the authenticated user.

    Args:
        task_id: ID of the task to delete
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Delete the task
        deleted = TaskService.delete_task(
            session=session,
            user_id=user_id_uuid,
            task_id=task_id
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail=create_error_response("NOT_FOUND", "Task not found").dict()
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to delete task: {str(e)}").dict()
        )


@router.patch("/{task_id}/complete", response_model=TaskResponse)
def toggle_task_completion(
    task_id: UUID,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskResponse:
    """
    Toggle the completion status of a task for the authenticated user.

    Args:
        task_id: ID of the task to update
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskResponse: The updated task with toggled completion status
    """
    try:
        # Convert the user_id string to UUID for database operations
        user_id_uuid = UUID(current_user_id)

        # Toggle completion status
        db_task = TaskService.toggle_completion(
            session=session,
            user_id=user_id_uuid,
            task_id=task_id
        )

        if not db_task:
            raise HTTPException(
                status_code=404,
                detail=create_error_response("NOT_FOUND", "Task not found").dict()
            )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=create_error_response("INTERNAL_ERROR", f"Failed to toggle task completion: {str(e)}").dict()
        )