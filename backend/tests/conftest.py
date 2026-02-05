import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine
from sqlmodel.pool import StaticPool
from sqlalchemy import event
from contextlib import contextmanager

from src.main import app
from src.models.database import get_session, engine
from src.models.task import Task
from src.config import Settings


@pytest.fixture(name="db_engine")
def db_engine_fixture():
    """
    Create an in-memory SQLite database engine for testing.

    Returns:
        Engine: SQLAlchemy engine connected to an in-memory SQLite database
    """
    # Use an in-memory SQLite database for testing
    sqlite_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create tables
    SQLModel.metadata.create_all(bind=sqlite_engine)

    yield sqlite_engine


@pytest.fixture(name="session")
def session_fixture(db_engine):
    """
    Create a database session for testing.

    Args:
        db_engine: SQLAlchemy engine for the test database

    Yields:
        Session: Database session for testing
    """
    from sqlmodel import Session

    with Session(db_engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(db_engine):
    """
    Create a test client for the FastAPI app.

    Args:
        db_engine: SQLAlchemy engine for the test database

    Yields:
        TestClient: Test client for making requests to the API
    """
    def get_test_session():
        with Session(db_engine) as session:
            yield session

    # Override the get_session dependency
    app.dependency_overrides[get_session] = get_test_session

    with TestClient(app) as client:
        yield client