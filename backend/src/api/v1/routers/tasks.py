from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from uuid import UUID

from ....auth.dependencies import get_current_user_id
from ....models.task import Task, TaskUpdate
from ....models.database import get_session
from ....api.schemas.task import (
    TaskCreate, TaskResponse, TaskListResponse, TaskToggleResponse
)
from ....api.handlers.errors import (
    handle_not_found, handle_forbidden_access, handle_validation_error
)

from sqlmodel import Session, select
from datetime import datetime


class TaskService:
    """
    Service class for handling task-related business logic with ownership enforcement.
    """

    @staticmethod
    def create_task(*, session: Session, user_id: str, task_data: TaskCreate) -> Task:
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
            raise HTTPException(
                status_code=400,
                detail="Title is required and cannot be empty"
            )

        # Create the task with the authenticated user's ID
        db_task = Task(
            user_id=UUID(user_id),
            title=task_data.title.strip(),
            description=task_data.description,
            is_completed=task_data.is_completed,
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
        user_id: str,
        page: int = 1,
        page_size: int = 20,
        completed: Optional[bool] = None
    ) -> TaskListResponse:
        """
        Get a paginated list of tasks for a user with optional filtering.

        Args:
            session: Database session
            user_id: ID of the user whose tasks to retrieve
            page: Page number (1-based)
            page_size: Number of items per page
            completed: Optional filter for completion status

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

        # Build query with user_id filter
        query = select(Task).where(Task.user_id == UUID(user_id))

        # Apply completion filter if specified
        if completed is not None:
            query = query.where(Task.is_completed == completed)

        # Get total count
        total = session.exec(query).all()
        total_count = len(total)

        # Calculate offset
        offset = (page - 1) * page_size

        # Apply pagination and ordering
        query = query.offset(offset).limit(page_size).order_by(Task.created_at.desc())
        tasks = session.exec(query).all()

        # Calculate total pages
        total_pages = (total_count + page_size - 1) // page_size if page_size > 0 else 0

        # Create response
        response = TaskListResponse(
            items=[TaskResponse.from_orm(task) for task in tasks],
            total=total_count,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

        return response

    @staticmethod
    def get_task(*, session: Session, user_id: str, task_id: UUID) -> Optional[Task]:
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
        query = select(Task).where(Task.user_id == UUID(user_id), Task.id == task_id)
        task = session.exec(query).first()

        return task

    @staticmethod
    def update_task(
        *,
        session: Session,
        user_id: str,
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
    def delete_task(*, session: Session, user_id: str, task_id: UUID) -> bool:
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
    def toggle_completion(*, session: Session, user_id: str, task_id: UUID) -> Optional[Task]:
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


# Create the API router
router = APIRouter(prefix="/tasks", tags=["tasks"])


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
        # Create the task
        db_task = TaskService.create_task(
            session=session,
            user_id=current_user_id,
            task_data=task_data
        )

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create task: {str(e)}"
        )


@router.get("/", response_model=TaskListResponse)
def get_tasks(
    current_user_id: str = Depends(get_current_user_id),
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    session: Session = Depends(get_session)
) -> TaskListResponse:
    """
    Get a list of tasks for the authenticated user with pagination and filtering.

    Args:
        current_user_id: ID of the authenticated user (extracted from JWT token)
        page: Page number (1-based)
        page_size: Number of items per page (max 100)
        completed: Filter by completion status (true/false/none)
        session: Database session

    Returns:
        TaskListResponse: Paginated response with tasks
    """
    try:
        # Get tasks with pagination and filtering
        response = TaskService.get_tasks(
            session=session,
            user_id=current_user_id,
            page=page,
            page_size=page_size,
            completed=completed
        )

        return response
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve tasks: {str(e)}"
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
        # Get the task with user_id filter
        db_task = TaskService.get_task(
            session=session,
            user_id=current_user_id,
            task_id=task_id
        )

        if not db_task:
            raise handle_not_found("task", str(task_id))

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve task: {str(e)}"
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
        # Update the task
        db_task = TaskService.update_task(
            session=session,
            user_id=current_user_id,
            task_id=task_id,
            task_update=task_update
        )

        if not db_task:
            raise handle_not_found("task", str(task_id))

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update task: {str(e)}"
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
        # Update the task
        db_task = TaskService.update_task(
            session=session,
            user_id=current_user_id,
            task_id=task_id,
            task_update=task_update
        )

        if not db_task:
            raise handle_not_found("task", str(task_id))

        return TaskResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update task: {str(e)}"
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
        # Delete the task
        deleted = TaskService.delete_task(
            session=session,
            user_id=current_user_id,
            task_id=task_id
        )

        if not deleted:
            raise handle_not_found("task", str(task_id))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete task: {str(e)}"
        )


@router.patch("/{task_id}/complete", response_model=TaskToggleResponse)
def toggle_task_completion(
    task_id: UUID,
    current_user_id: str = Depends(get_current_user_id),
    session: Session = Depends(get_session)
) -> TaskToggleResponse:
    """
    Toggle the completion status of a task for the authenticated user.

    Args:
        task_id: ID of the task to update
        current_user_id: ID of the authenticated user (extracted from JWT token)
        session: Database session

    Returns:
        TaskToggleResponse: The updated task with toggled completion status
    """
    try:
        # Toggle completion status
        db_task = TaskService.toggle_completion(
            session=session,
            user_id=current_user_id,
            task_id=task_id
        )

        if not db_task:
            raise handle_not_found("task", str(task_id))

        return TaskToggleResponse.from_orm(db_task)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to toggle task completion: {str(e)}"
        )