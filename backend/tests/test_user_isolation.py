import pytest
from uuid import uuid4
from src.models.task import Task
from src.api.schemas.task import TaskCreate


def test_user_isolation_create(client, session):
    """
    Test that users can only create tasks for themselves.

    Args:
        client: Test client for making requests
        session: Database session for verification
    """
    user1_id = str(uuid4())
    user2_id = str(uuid4())

    # Create a task for user1
    task_data = {
        "title": "User 1 Task",
        "description": "This belongs to user 1"
    }

    response = client.post(f"/users/{user1_id}/tasks", json=task_data)
    assert response.status_code == 201

    # Verify the task was created
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["user_id"] == user1_id

    # Verify that user1 can see their task
    response = client.get(f"/users/{user1_id}/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "User 1 Task"


def test_user_isolation_read(client, session):
    """
    Test that users can only read their own tasks.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    # Create tasks for different users
    user1_id = uuid4()
    user2_id = uuid4()

    # Create task for user1
    task1 = Task(
        user_id=user1_id,
        title="User 1 Task",
        description="This belongs to user 1",
        is_completed=False
    )
    # Create task for user2
    task2 = Task(
        user_id=user2_id,
        title="User 2 Task",
        description="This belongs to user 2",
        is_completed=False
    )

    session.add_all([task1, task2])
    session.commit()
    session.refresh_all([task1, task2])

    # User1 should be able to access their own task
    response = client.get(f"/users/{user1_id}/tasks/{task1.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(task1.id)
    assert data["title"] == "User 1 Task"

    # User1 should NOT be able to access user2's task
    response = client.get(f"/users/{user1_id}/tasks/{task2.id}")
    assert response.status_code == 404

    # User2 should be able to access their own task
    response = client.get(f"/users/{user2_id}/tasks/{task2.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == str(task2.id)
    assert data["title"] == "User 2 Task"

    # User2 should NOT be able to access user1's task
    response = client.get(f"/users/{user2_id}/tasks/{task1.id}")
    assert response.status_code == 404


def test_user_isolation_update(client, session):
    """
    Test that users can only update their own tasks.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    # Create tasks for different users
    user1_id = uuid4()
    user2_id = uuid4()

    # Create task for user1
    task1 = Task(
        user_id=user1_id,
        title="User 1 Original Task",
        description="Original description",
        is_completed=False
    )
    # Create task for user2
    task2 = Task(
        user_id=user2_id,
        title="User 2 Original Task",
        description="Original description",
        is_completed=False
    )

    session.add_all([task1, task2])
    session.commit()
    session.refresh_all([task1, task2])

    # User1 should be able to update their own task
    update_data = {
        "title": "User 1 Updated Task",
        "description": "Updated description"
    }
    response = client.put(f"/users/{user1_id}/tasks/{task1.id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "User 1 Updated Task"

    # User1 should NOT be able to update user2's task
    response = client.put(f"/users/{user1_id}/tasks/{task2.id}", json=update_data)
    assert response.status_code == 404

    # Verify user2's task remains unchanged
    response = client.get(f"/users/{user2_id}/tasks/{task2.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "User 2 Original Task"


def test_user_isolation_delete(client, session):
    """
    Test that users can only delete their own tasks.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    # Create tasks for different users
    user1_id = uuid4()
    user2_id = uuid4()

    # Create task for user1
    task1 = Task(
        user_id=user1_id,
        title="User 1 Task to Delete",
        description="This will be deleted by user 1",
        is_completed=False
    )
    # Create task for user2
    task2 = Task(
        user_id=user2_id,
        title="User 2 Task to Delete",
        description="This will be deleted by user 2",
        is_completed=False
    )

    session.add_all([task1, task2])
    session.commit()
    session.refresh_all([task1, task2])

    # User1 should be able to delete their own task
    response = client.delete(f"/users/{user1_id}/tasks/{task1.id}")
    assert response.status_code == 204

    # Verify user1's task is gone
    response = client.get(f"/users/{user1_id}/tasks/{task1.id}")
    assert response.status_code == 404

    # User1 should NOT be able to delete user2's task
    response = client.delete(f"/users/{user1_id}/tasks/{task2.id}")
    assert response.status_code == 404

    # Verify user2's task still exists
    response = client.get(f"/users/{user2_id}/tasks/{task2.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "User 2 Task to Delete"


def test_user_isolation_toggle_completion(client, session):
    """
    Test that users can only toggle completion status of their own tasks.

    Args:
        client: Test client for making requests
        session: Database session for setup
    """
    # Create tasks for different users
    user1_id = uuid4()
    user2_id = uuid4()

    # Create task for user1
    task1 = Task(
        user_id=user1_id,
        title="User 1 Toggle Task",
        description="Task for user 1 to toggle",
        is_completed=False
    )
    # Create task for user2
    task2 = Task(
        user_id=user2_id,
        title="User 2 Toggle Task",
        description="Task for user 2 to toggle",
        is_completed=False
    )

    session.add_all([task1, task2])
    session.commit()
    session.refresh_all([task1, task2])

    # User1 should be able to toggle their own task
    response = client.patch(f"/users/{user1_id}/tasks/{task1.id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert data["is_completed"] is True

    # User1 should NOT be able to toggle user2's task
    response = client.patch(f"/users/{user1_id}/tasks/{task2.id}/complete")
    assert response.status_code == 404

    # Verify user2's task completion status is unchanged
    response = client.get(f"/users/{user2_id}/tasks/{task2.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["is_completed"] is False