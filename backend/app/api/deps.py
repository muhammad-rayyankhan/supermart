"""
Last edited at: Nov 1, 2026

Purpose: Provides reusable API dependencies for authentication
and retrieving the currently authenticated user.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import verify_access_token
from app.db.session import get_db
from app.models.user import User


# Extracts the Bearer token from the Authorization header.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Verifies the access token and retrieves the authenticated user."""

    # Reject requests that do not contain a Bearer token.
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify the JWT and retrieve its user ID.
    user_id = verify_access_token(credentials.credentials)

    # Reject invalid or expired tokens.
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Find the corresponding user in the database.
    user = db.query(User).filter(User.id == user_id).first()

    # Reject users who do not exist or whose accounts are inactive.
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Return the authenticated user to the protected endpoint.
    return user

def require_role(*allowed_roles: str):
    """
    Creates a dependency that allows access only to users
    whose roles are included in the allowed roles.
    """

    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        # Reject users whose role is not permitted.
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return current_user

    return role_checker