"""
Last edited at: Oct 31, 2026

Purpose: Provides secure password hashing and password verification
using the Argon2id password-hashing algorithm.
"""

from pwdlib import PasswordHash

# Creates the recommended password-hashing configuration.
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Converts a plain-text password into a secure password hash."""
    return password_hasher.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Checks whether a password matches its stored hash."""
    return password_hasher.verify(password, hashed_password)
