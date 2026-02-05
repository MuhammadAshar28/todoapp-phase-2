from pydantic import BaseModel
from typing import Optional


class AuthenticatedUser(BaseModel):
    """
    Model representing an authenticated user with extracted identity information.
    """
    user_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    is_authenticated: bool = True


class AuthenticatedRequest(BaseModel):
    """
    Model representing an authenticated request with user context.
    """
    user: AuthenticatedUser
    token_valid: bool
    timestamp: Optional[str] = None


class AuthError(BaseModel):
    """
    Model representing an authentication error response.
    """
    error_code: str
    message: str
    timestamp: Optional[str] = None