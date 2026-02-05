import pytest
from uuid import uuid4
from src.models.task import Task
from src.api.schemas.task import TaskCreate, TaskUpdate


def test_create_task(client, session):
    """
    Test creating a new task via the API.

    Args:
        client: Test client for making requests
        session: Database session for verification
    """
    user_id = str(uuid4())
    task_data = {
        "title": "Test Task",
        "description": "This is a test task"
    }

    # Create a task
    response = client.post(f"/users/{user_id}/tasks", json=task_data)

    assert response.status_code == 201

    # Verify response
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["user_id"] == user_id
    assert data["is_completed"] is False
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data

    # Verify task exists in database
    task = session.get(Task, data["id"])
    assert task is not None
    assert task.title == task_data["title"]
    assert task.description == task_data["description"]
    assert str(task.user_id) == user_id


def test_get_task(client, session):
    """
    Test getting a specific task via the API.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = str(uuid4())

    # Create a task in the database
    task = Task(
        user_id=uuid4(),
        title="Existing Task",
        description="This task already exists",
        is_completed=False
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Try to get the task (should fail as user_id doesn't match)
    response = client.get(f"/users/{user_id}/tasks/{task.id}")
    assert response.status_code == 404

    # Now create a task for the correct user
    user_task = Task(
        user_id=uuid4(),  # Create a new UUID to match with user_id
        title="User's Task",
        description="This task belongs to the user",
        is_completed=False
    )
    session.add(user_task)
    session.commit()
    session.refresh(user_task)

    # Update the user_id to match the task's user_id
    response = client.get(f"/users/{user_task.user_id}/tasks/{user_task.id}")
    assert response.status_code == 200

    data = response.json()
    assert data["id"] == str(user_task.id)
    assert data["title"] == user_task.title
    assert data["description"] == user_task.description
    assert data["is_completed"] == user_task.is_completed


def test_get_task_list(client, session):
    """
    Test getting a list of tasks for a user.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = str(uuid4())

    # Create multiple tasks for the user
    user_task1 = Task(
        user_id=uuid4(),  # We'll update this to match user_id
        title="Task 1",
        description="First test task",
        is_completed=False
    )
    user_task2 = Task(
        user_id=uuid4(),  # We'll update this to match user_id
        title="Task 2",
        description="Second test task",
        is_completed=True
    )
    session.add_all([user_task1, user_task2])
    session.commit()

    # Update user_ids to match the test user_id
    user_task1.user_id = uuid4()  # Create new UUIDs
    user_task2.user_id = user_task1.user_id
    session.add_all([user_task1, user_task2])
    session.commit()

    # Get tasks for the user
    response = client.get(f"/users/{user_task1.user_id}/tasks")
    assert response.status_code == 200

    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) >= 2  # At least 2 tasks for this user


def test_update_task(client, session):
    """
    Test updating a task via the API.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = uuid4()

    # Create a task for the user
    task = Task(
        user_id=user_id,
        title="Original Task",
        description="Original description",
        is_completed=False
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Update the task
    update_data = {
        "title": "Updated Task",
        "description": "Updated description",
        "is_completed": True
    }
    response = client.put(f"/users/{user_id}/tasks/{task.id}", json=update_data)
    assert response.status_code == 200

    # Verify response
    data = response.json()
    assert data["title"] == update_data["title"]
    assert data["description"] == update_data["description"]
    assert data["is_completed"] == update_data["is_completed"]


def test_partial_update_task(client, session):
    """
    Test partially updating a task via the API.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = uuid4()

    # Create a task for the user
    task = Task(
        user_id=user_id,
        title="Original Task",
        description="Original description",
        is_completed=False
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Partially update the task (only title)
    update_data = {
        "title": "Partially Updated Task"
    }
    response = client.patch(f"/users/{user_id}/tasks/{task.id}", json=update_data)
    assert response.status_code == 200

    # Verify response
    data = response.json()
    assert data["title"] == update_data["title"]
    # Description should remain unchanged
    assert data["description"] == task.description
    # Completion status should remain unchanged
    assert data["is_completed"] == task.is_completed


def test_delete_task(client, session):
    """
    Test deleting a task via the API.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = uuid4()

    # Create a task for the user
    task = Task(
        user_id=user_id,
        title="Task to Delete",
        description="This task will be deleted",
        is_completed=False
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Delete the task
    response = client.delete(f"/users/{user_id}/tasks/{task.id}")
    assert response.status_code == 204

    # Verify task no longer exists
    response = client.get(f"/users/{user_id}/tasks/{task.id}")
    assert response.status_code == 404


def test_toggle_task_completion(client, session):
    """
    Test toggling a task's completion status via the API.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    user_id = uuid4()

    # Create a task for the user (initially not completed)
    task = Task(
        user_id=user_id,
        title="Toggle Completion Task",
        description="Task for testing completion toggle",
        is_completed=False
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Toggle completion status
    response = client.patch(f"/users/{user_id}/tasks/{task.id}/complete")
    assert response.status_code == 200

    # Verify response - task should now be completed
    data = response.json()
    assert data["is_completed"] is True

    # Toggle again - task should be incomplete
    response = client.patch(f"/users/{user_id}/tasks/{task.id}/complete")
    assert response.status_code == 200

    data = response.json()
    assert data["is_completed"] is False