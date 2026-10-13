"""
Created at: Oct, 13 2026
Purpose: To test the connection
"""

from sqlalchemy import text

from app.db.session import engine


with engine.connect() as connection:
    result = connection.execute(text("SELECT 1"))
    print(result.scalar())