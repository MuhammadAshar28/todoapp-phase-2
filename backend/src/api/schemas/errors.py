from pydantic import BaseModel
from typing import Optional, Dict, Any


class ErrorResponse(BaseModel):
    """
    Standard error response schema for the API.

    Attributes:
        error: Dictionary containing error details
    """
    error: Dict[str, Any]


def create_error_response(code: str, message: str, details: Optional[Dict[str, Any]] = None) -> ErrorResponse:
    """
    Helper function to create standardized error responses.

    Args:
        code: Error code (e.g., VALIDATION_ERROR, NOT_FOUND, INTERNAL_ERROR)
        message: Human-readable error message
        details: Optional additional error details (e.g., validation errors)

    Returns:
        ErrorResponse: A standardized error response object
    """
    error_dict = {
        "code": code,
        "message": message,
    }
    if details is not None:
        error_dict["details"] = details

    return ErrorResponse(error=error_dict)


# Predefined error responses
def validation_error_response(message: str = "Validation error", details: Optional[Dict[str, Any]] = None) -> ErrorResponse:
    """Create a validation error response."""
    return create_error_response("VALIDATION_ERROR", message, details)


def not_found_error_response(message: str = "Resource not found") -> ErrorResponse:
    """Create a not found error response."""
    return create_error_response("NOT_FOUND", message)


def unauthorized_error_response(message: str = "Unauthorized access") -> ErrorResponse:
    """Create an unauthorized error response."""
    return create_error_response("UNAUTHORIZED", message)


def internal_error_response(message: str = "Internal server error") -> ErrorResponse:
    """Create an internal server error response."""
    return create_error_response("INTERNAL_ERROR", message)