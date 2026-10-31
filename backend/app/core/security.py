"""
Last edited at: Oct 31, 2026

Purpose: Provides secure password hashing using Argon2id
and JWT access-token creation and verification.
"""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


# Creates the recommended password-hashing configuration.
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Converts a plain-text password into a secure password hash."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Checks whether a password matches its stored hash."""
    return password_hasher.verify(password, hashed_password)


def create_access_token(user_id: int) -> str:
    """Creates a signed JWT access token for an authenticated user."""

    # Set the token's issue time and expiration time.
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    # Store the user's ID and token timestamps in the payload.
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "type": "access",
    }

    # Sign the token using the configured secret and algorithm.
    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def verify_access_token(token: str) -> int | None:
    """Verifies a JWT and returns its user ID, or None if invalid."""

    try:
        # Decode the token and verify its signature and expiration.
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        # Accept only access tokens.
        if payload.get("type") != "access":
            return None

        # Read the user's ID from the token subject.
        user_id = payload.get("sub")

        # Ensure the user ID is a positive integer.
        if not isinstance(user_id, str) or not user_id.isdigit():
            return None

        parsed_user_id = int(user_id)

        return parsed_user_id if parsed_user_id > 0 else None

    except (jwt.InvalidTokenError, TypeError, ValueError):
        # Invalid, expired, or incorrectly formatted tokens are rejected.
        return None