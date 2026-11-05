
"""
Created at: Nov 5, 2026

Purpose: Creates initial staff accounts for the Supermart
Stock Replenishment System using securely hashed passwords.
"""

from getpass import getpass

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User


def create_staff_user(db, full_name: str, email: str, role: str):
    """Creates a staff account if the email does not already exist."""

    # Check whether an account with this email already exists.
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        print(f"Account already exists: {email}")
        return

    # Ask for the password without displaying it in the terminal.
    password = getpass(f"Enter password for {email}: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match. Account was not created.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    # Hash the password before storing it.
    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )

    db.add(user)
    db.commit()

    print(f"Created account: {email} ({role})")


def main():
    """Creates the three initial staff accounts."""

    db = SessionLocal()

    try:
        # Create the shelf staff account.
        create_staff_user(
            db,
            "Shelf Staff",
            "shelf.staff@example.com",
            "shelf_staff",
        )

        # Create the supervisor account.
        create_staff_user(
            db,
            "Supervisor",
            "supervisor@example.com",
            "supervisor",
        )

        # Create the store staff account.
        create_staff_user(
            db,
            "Store Staff",
            "store.staff@example.com",
            "store_staff",
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()
