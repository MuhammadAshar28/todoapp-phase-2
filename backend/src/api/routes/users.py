from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from ...auth.dependencies import get_current_user, get_current_user_id
from ...auth.utils import validate_user_access
from ...auth.models import AuthenticatedUser

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/{user_id}", response_model=Dict[str, Any])
async def get_user_data(
    user_id: str,
    current_user_id: str = Depends(get_current_user_id)
):
    """
    Retrieve user's own data. Validates that the authenticated user is accessing their own data.

    Args:
        user_id: The user ID in the URL path
        current_user_id: The user ID extracted from the JWT token (via dependency)

    Returns:
        User data if the token user ID matches the URL user ID

    Raises:
        HTTPException: If the token user ID doesn't match the URL user ID (403)
        HTTPException: If the token is invalid (401)
    """
    # Validate that the user ID in the token matches the user ID in the URL
    validate_user_access(current_user_id, user_id)

    # In a real implementation, you would fetch user data from the database
    # For now, returning a mock response to demonstrate the concept
    return {
        "user_id": user_id,
        "name": f"User {user_id}",
        "email": f"user_{user_id}@example.com",
        "message": "Successfully accessed user data"
    }


@router.get("/{user_id}/profile", response_model=Dict[str, Any])
async def get_user_profile(
    user_id: str,
    current_user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Retrieve user's profile data. Validates that the authenticated user is accessing their own profile.

    Args:
        user_id: The user ID in the URL path
        current_user: The authenticated user object (via dependency)

    Returns:
        User profile data if the token user ID matches the URL user ID

    Raises:
        HTTPException: If the token user ID doesn't match the URL user ID (403)
        HTTPException: If the token is invalid (401)
    """
    # Validate that the user ID in the token matches the user ID in the URL
    validate_user_access(current_user.user_id, user_id)

    # Return user profile data
    return {
        "user_id": current_user.user_id,
        "name": current_user.name,
        "email": current_user.email,
        "profile": {
            "bio": "Sample bio for user",
            "avatar_url": f"https://example.com/avatar/{user_id}.jpg"
        }
    }