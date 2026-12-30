"""
Created at: Oct 30, 2026
Last edited at: Oct 31, 2026
Purpose: Defines API endpoints for creating, viewing, updating, and deleting stock locations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.stock_location import StockLocation
from app.models.user import User
from app.schemas.stock import (
    StockLocationCreate,
    StockLocationResponse,
    StockLocationUpdate,
)

# Creates a router for stock location related API endpoints
router = APIRouter(
    prefix="/stock-locations",
    tags=["Stock Locations"]
)

@router.get("/", response_model=list[StockLocationResponse])
def get_stock_locations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns all stock locations"""
    statement = select(StockLocation).order_by(StockLocation.id)
    return db.scalars(statement).all()

@router.get("/{location_id}", response_model=StockLocationResponse)
def get_stock_location(
    location_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns one stock location using its database ID"""
    location = db.get(StockLocation, location_id)

    if location is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock location not found"
        )

    return location

@router.post("/", response_model=StockLocationResponse, status_code=status.HTTP_201_CREATED)
def create_stock_location(
    location_data: StockLocationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Creates a new stock location"""
    location = StockLocation(
        name=location_data.name,
        location_type=location_data.location_type
    )

    db.add(location)

    try:
        db.commit()
        db.refresh(location)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A stock location with this name already exists"
        )

    return location

@router.put("/{location_id}", response_model=StockLocationResponse)
def update_stock_location(
    location_id: int,
    location_data: StockLocationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Updates the supplied fields of an existing stock location"""
    location = db.get(StockLocation, location_id)

    if location is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock location not found"
        )

    update_data = location_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields were provided for update"
        )

    for field, value in update_data.items():
        setattr(location, field, value)

    try:
        db.commit()
        db.refresh(location)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A stock location with this name already exists"
        )

    return location

@router.delete("/{location_id}", response_model=StockLocationResponse)
def deactivate_stock_location(
    location_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Deactivates a stock location without deleting its database record"""
    location = db.get(StockLocation, location_id)

    if location is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock location not found"
        )

    location.is_active = False

    try:
        db.commit()
        db.refresh(location)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This stock location could not be deactivated due to a data conflict"
        )

    return location