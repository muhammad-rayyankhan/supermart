"""
Created at: Oct 31, 2026
Purpose: Defines API endpoints for creating, viewing, and updating stock balances for products at different stock locations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.stock_balance import StockBalance
from app.models.user import User
from app.schemas.stock import (
    StockBalanceCreate,
    StockBalanceResponse,
    StockBalanceUpdate,
)

# Creates a router for stock balance related API endpoints
router = APIRouter(
    prefix="/stock-balances",
    tags=["Stock Balances"]
)

@router.get("/", response_model=list[StockBalanceResponse])
def get_stock_balances(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns all stock balance records"""
    statement = select(StockBalance).order_by(StockBalance.id)
    return db.scalars(statement).all()

@router.get("/{balance_id}", response_model=StockBalanceResponse)
def get_stock_balance(
    balance_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns one stock balance using its database ID"""
    balance = db.get(StockBalance, balance_id)

    if balance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock balance not found"
        )

    return balance

# Temporary direct-create endpoint; Phase 4.2 replaces stock changes with audited inventory transactions.
@router.post("/", response_model=StockBalanceResponse, status_code=status.HTTP_201_CREATED)
def create_stock_balance(
    balance_data: StockBalanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor", "store_staff")),
):
    """Creates a stock balance for a product at a location"""
    balance = StockBalance(
        product_id=balance_data.product_id,
        location_id=balance_data.location_id,
        quantity=balance_data.quantity
    )

    db.add(balance)

    try:
        db.commit()
        db.refresh(balance)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "The product or location does not exist, "
                "or a balance already exists for this product and location"
            )
        )

    return balance

# Temporary direct-update endpoint; Phase 4.2 replaces stock changes with audited inventory transactions.
@router.put("/{balance_id}", response_model=StockBalanceResponse)
def update_stock_balance(
    balance_id: int,
    balance_data: StockBalanceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Updates the quantity of an existing stock balance"""
    balance = db.get(StockBalance, balance_id)

    if balance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock balance not found"
        )

    balance.quantity = balance_data.quantity

    try:
        db.commit()
        db.refresh(balance)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The stock balance could not be updated"
        )

    return balance
