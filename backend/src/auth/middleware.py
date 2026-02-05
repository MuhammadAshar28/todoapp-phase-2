from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .utils import verify_token
from typing import Dict, Any


class AuthMiddleware:
    """
    Authentication middleware class to handle JWT token validation.

    This middleware can be used to protect routes by validating JWT tokens
    and extracting user information from them.
    """

    def __init__(self):
        self.security = HTTPBearer()

    async def authenticate_request(self, request: Request) -> Dict[str, Any]:
        """
        Authenticate the incoming request by validating the JWT token.

        Args:
            request: FastAPI request object

        Returns:
            Dictionary containing user information extracted from the token

        Raises:
            HTTPException: If the token is missing, invalid, or could not be validated
        """
        # Extract authorization header
        authorization = request.headers.get("Authorization")

        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header is required",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Verify the token
        try:
            # Extract token from "Bearer <token>" format
            if authorization.startswith("Bearer "):
                token = authorization[7:]
            else:
                token = authorization

            user_data = verify_token(token)

            # Return user data with authentication status
            return {
                "user_id": user_data.get("sub"),
                "name": user_data.get("name", ""),
                "email": user_data.get("email", ""),
                "is_authenticated": True,
                "raw_token_data": user_data
            }
        except HTTPException:
            # Re-raise HTTP exceptions from verify_token
            raise
        except Exception:
            # Handle any other exceptions during token verification
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )


# Create a global instance of the middleware
auth_middleware = AuthMiddleware()


# Convenience function for dependency injection
async def get_current_user_from_middleware(request: Request) -> Dict[str, Any]:
    """
    Convenience function to get the current user from the request using the auth middleware.

    This can be used with FastAPI's Depends for dependency injection.
    """
    return await auth_middleware.authenticate_request(request)