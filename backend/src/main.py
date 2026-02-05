from fastapi import FastAPI, Depends, HTTPException
from contextlib import asynccontextmanager
from typing import Generator
import logging

from .api.routes.tasks import router as legacy_tasks_router
from .api.routes.users import router as users_router
from .api.v1.routers.tasks import router as v1_tasks_router
from .models.database import create_tables
from .api.schemas.errors import create_error_response


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> Generator:
    """
    Lifespan event handler for the FastAPI application.

    This runs startup and shutdown events.
    """
    # Startup
    logger.info("Initializing database tables...")
    create_tables()
    logger.info("Database tables initialized.")

    yield

    # Shutdown
    logger.info("Shutting down...")


# Create FastAPI app with lifespan
app = FastAPI(
    title="Todo Backend API",
    description="Backend API for the Todo Full-Stack Web Application",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """
    Root endpoint for health check.

    Returns:
        dict: Health check response
    """
    return {"message": "Todo Backend API is running!"}


# Include API routes
# Legacy routes (may be deprecated in future versions)
app.include_router(legacy_tasks_router, prefix="/users/{user_id}", tags=["legacy-tasks"])

# New API v1 routes with full ownership enforcement
app.include_router(v1_tasks_router, prefix="/api/v1", tags=["tasks-v1"])
app.include_router(users_router, prefix="/api/v1/users", tags=["users"])


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """
    General exception handler for unexpected errors.

    Args:
        request: The incoming request
        exc: The exception that occurred

    Returns:
        JSON response with error details
    """
    logger.error(f"Unexpected error occurred: {exc}")
    return create_error_response(
        "INTERNAL_ERROR",
        "An unexpected error occurred",
        {"detail": str(exc)}
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """
    Exception handler for HTTP exceptions.

    Args:
        request: The incoming request
        exc: The HTTP exception that occurred

    Returns:
        JSON response with error details
    """
    return create_error_response(
        exc.detail.get("code", "HTTP_ERROR") if isinstance(exc.detail, dict) else "HTTP_ERROR",
        str(exc.detail),
        {"status_code": exc.status_code}
    )


if __name__ == "__main__":
    import uvicorn
    from .config import settings

    # Run the application
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )