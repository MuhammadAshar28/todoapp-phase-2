from fastapi import HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from enum import Enum
import logging


class ErrorCode(str, Enum):
    """Enumeration of error codes for API responses."""

    # Validation errors
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_INPUT = "INVALID_INPUT"

    # Authentication/Authorization errors
    UNAUTHORIZED_ACCESS = "UNAUTHORIZED_ACCESS"
    FORBIDDEN_ACCESS = "FORBIDDEN_ACCESS"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"

    # Resource errors
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    RESOURCE_ALREADY_EXISTS = "RESOURCE_ALREADY_EXISTS"

    # Business logic errors
    BUSINESS_RULE_VIOLATION = "BUSINESS_RULE_VIOLATION"

    # System errors
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"


class ErrorResponse(BaseModel):
    """
    Standardized error response schema.

    Attributes:
        error_code: Machine-readable error code
        message: Human-readable error message
        details: Optional additional error details
        timestamp: Timestamp of when the error occurred
    """
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None


def create_error_response(
    error_code: str,
    message: str,
    details: Optional[Dict[str, Any]] = None
) -> ErrorResponse:
    """
    Create a standardized error response.

    Args:
        error_code: Error code from ErrorCode enum
        message: Human-readable error message
        details: Optional additional error details

    Returns:
        ErrorResponse instance with the provided data
    """
    return ErrorResponse(
        error_code=error_code,
        message=message,
        details=details
    )


def handle_not_found(resource_type: str, resource_id: str) -> HTTPException:
    """
    Create a standardized 404 Not Found exception.

    Args:
        resource_type: Type of resource that was not found
        resource_id: ID of the resource that was not found

    Returns:
        HTTPException with 404 status code
    """
    return HTTPException(
        status_code=404,
        detail=create_error_response(
            error_code=ErrorCode.RESOURCE_NOT_FOUND,
            message=f"{resource_type} with ID {resource_id} not found"
        ).dict()
    )


def handle_forbidden_access(resource_type: str, resource_id: str) -> HTTPException:
    """
    Create a standardized 403 Forbidden exception for ownership violations.

    Args:
        resource_type: Type of resource with access violation
        resource_id: ID of the resource with access violation

    Returns:
        HTTPException with 403 status code
    """
    return HTTPException(
        status_code=403,
        detail=create_error_response(
            error_code=ErrorCode.FORBIDDEN_ACCESS,
            message=f"Access denied: You do not own this {resource_type} (ID: {resource_id})"
        ).dict()
    )


def handle_unauthorized_access() -> HTTPException:
    """
    Create a standardized 401 Unauthorized exception.

    Returns:
        HTTPException with 401 status code
    """
    return HTTPException(
        status_code=401,
        detail=create_error_response(
            error_code=ErrorCode.UNAUTHORIZED_ACCESS,
            message="Authentication credentials were invalid or missing"
        ).dict()
    )


def handle_validation_error(message: str, details: Optional[Dict[str, Any]] = None) -> HTTPException:
    """
    Create a standardized 400 Validation Error exception.

    Args:
        message: Error message describing the validation issue
        details: Optional additional details about the validation error

    Returns:
        HTTPException with 400 status code
    """
    return HTTPException(
        status_code=400,
        detail=create_error_response(
            error_code=ErrorCode.VALIDATION_ERROR,
            message=message,
            details=details
        ).dict()
    )


def log_api_error(error: Exception, endpoint: str, user_id: Optional[str] = None):
    """
    Log API errors for monitoring and debugging.

    Args:
        error: The exception that occurred
        endpoint: The API endpoint where the error occurred
        user_id: Optional user ID if available
    """
    logger = logging.getLogger(__name__)

    user_info = f" by user {user_id}" if user_id else ""
    logger.error(
        f"API Error in {endpoint}{user_info}: {str(error)}",
        extra={
            "endpoint": endpoint,
            "user_id": user_id,
            "error_type": type(error).__name__,
            "error_message": str(error)
        }
    )