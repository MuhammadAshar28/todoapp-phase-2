from sqlmodel import create_engine, Session
from sqlalchemy import MetaData
from typing import Generator
from .task import Task  # Import models to register them with SQLAlchemy
from ..config import settings


# Create the database engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # Log SQL queries in debug mode
)


def create_tables():
    """
    Create all database tables based on SQLModel models.
    This function should be called once at application startup.
    """
    from sqlmodel import SQLModel

    # Create all tables defined in SQLModel models
    SQLModel.metadata.create_all(bind=engine)


def get_session() -> Generator[Session, None, None]:
    """
    Dependency to get a database session.

    Yields:
        Session: A database session that will be automatically closed.
    """
    with Session(engine) as session:
        yield session


# Create a global metadata object for Alembic
metadata = MetaData()
metadata.reflect(bind=engine)