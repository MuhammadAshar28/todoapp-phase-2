import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from uuid import UUID
import jwt
from src.main import app
from src.config.settings import settings


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


def create_mock_token(user_id: str = "test-user-id", expires_in_minutes: int = 15):
    """Create a mock JWT token for testing."""
    import datetime

    # Create payload with user data
    payload = {
        "sub": user_id,
        "name": "Test User",
        "email": "test@example.com",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=expires_in_minutes),
        "iat": datetime.datetime.utcnow()
    }

    # Encode the token using the same secret and algorithm as in settings
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return token


def test_protected_route_without_token(client):
    """Test that protected routes return 401 when no token is provided."""
    response = client.get("/api/v1/tasks/")
    assert response.status_code == 401
    assert "detail" in response.json()


def test_protected_route_with_invalid_token(client):
    """Test that protected routes return 401 when an invalid token is provided."""
    headers = {"Authorization": "Bearer invalid-token"}
    response = client.get("/api/v1/tasks/")
    assert response.status_code == 401
    assert "detail" in response.json()


def test_protected_route_with_valid_token(client):
    """Test that protected routes work when a valid token is provided."""
    token = create_mock_token()
    headers = {"Authorization": f"Bearer {token}"}

    # This would normally require a valid user in the database
    # For this test, we just check that authentication passes
    response = client.get("/api/v1/tasks/", headers=headers)
    # The response might be 422 (validation error for missing query params) or 404 (no tasks)
    # But importantly, it's not 401 (unauthorized)
    assert response.status_code != 401


def test_user_data_access_with_matching_ids(client):
    """Test that a user can access their own data."""
    user_id = "test-user-id"
    token = create_mock_token(user_id=user_id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(f"/api/v1/users/{user_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == user_id


def test_cross_user_access_prevention(client):
    """Test that a user cannot access another user's data."""
    token_user_id = "user-a"
    url_user_id = "user-b"

    token = create_mock_token(user_id=token_user_id)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(f"/api/v1/users/{url_user_id}", headers=headers)
    assert response.status_code == 403  # Forbidden


def test_expired_token(client):
    """Test that expired tokens return 401."""
    import datetime

    # Create an expired token
    payload = {
        "sub": "test-user-id",
        "exp": datetime.datetime.utcnow() - datetime.timedelta(minutes=1),  # Expired 1 minute ago
        "iat": datetime.datetime.utcnow() - datetime.timedelta(minutes=2)
    }

    token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/tasks/", headers=headers)
    assert response.status_code == 401