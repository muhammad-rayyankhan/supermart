"""
Created at: Oct 31, 2026

Purpose: Provides authentication endpoints for staff login
and JWT access-token generation.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import verify_password, create_access_token
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import UserLogin, UserResponse


# Creates the authentication API router.
router = APIRouter(tags=["Authentication"])


@router.post("/auth/login")
def login(
    login_data: UserLogin,
    db: Session = Depends(get_db),
):
    """Authenticates a staff member and returns an access token."""

    # Find the staff account using the submitted email.
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    # Reject incorrect email or password.
    if user is None or not verify_password(
        login_data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    # Prevent inactive staff accounts from logging in.
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is inactive.",
        )

    # Generate a signed JWT for the authenticated user.
    access_token = create_access_token(user.id)

    # Return the token and safe user information.
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user),
    }