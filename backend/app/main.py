"""
Created at : Oct 4, 2026
Purpose : Starts and configures the FastAPI application/
"""

from fastapi import FastAPI

app = FastAPI(
    title="Supermart Stock Replenishment System",
    version="1.0.0",
)

@app.get("/health/live")
def health_check():
    return {"status": "ok"}