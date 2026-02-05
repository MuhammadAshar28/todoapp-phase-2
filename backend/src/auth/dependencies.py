from datetime import timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .utils import verify_token
from typing import Dict, Any


# Define the security scheme for JWT Bearer tokens
security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """
    Get the current authenticated user from the JWT token in the request.

    Args:
        credentials: HTTP authorization credentials from the request headers

    Returns:
        Dictionary containing user information extracted from the token

    Raises:
        HTTPException: If the token is invalid or could not be validated
    """
    token = credentials.credentials
    user_data = verify_token(token)

    # Return user data, ensuring required fields exist
    return {
        "user_id": user_data.get("sub"),
        "name": user_data.get("name", ""),
        "email": user_data.get("email", ""),
        "is_authenticated": True
    }


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Get the current user's ID from the JWT token in the request.

    Args:
        credentials: HTTP authorization credentials from the request headers

    Returns:
        User ID as a string

    Raises:
        HTTPException: If the token is invalid or could not be validated
    """
    token = credentials.credentials
    user_data = verify_token(token)

    user_id = user_data.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials: Missing user ID"
        )

    return user_id