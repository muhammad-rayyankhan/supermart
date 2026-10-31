"""
Created at : Oct 4, 2026
Last edited at : Oct 31, 2026
Purpose : Starts and configures the FastAPI application and register the API routers
"""

from fastapi import FastAPI

from app.api.v1.products import router as products_router
from app.api.v1.stock_locations import router as stock_locations_router
from app.api.v1.stock_balances import router as stock_balances_router
from app.api.v1.auth import router as auth_router

app = FastAPI(
    title="Supermart Stock Replenishment System",
    version="1.0.0",
)

# Registers the Product API endpoints under /api/v1
app.include_router(
    products_router,
    prefix="/api/v1"
)
app.include_router(
    stock_locations_router,
    prefix="/api/v1"
)
app.include_router(
    stock_balances_router,
    prefix="/api/v1"
)
app.include_router(
    auth_router,
    prefix="/api/v1"
)

@app.get("/health/live")
def health_check():
    return {"status": "ok"}