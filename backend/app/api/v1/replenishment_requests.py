"""
Created at: Oct 31, 2026
Last edited at: Nov 5, 2026

Purpose: Provides API endpoints for creating, viewing,
approving, and rejecting stock replenishment requests.
"""
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

from app.models.stock_balance import StockBalance

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.request_history import RequestHistory
from app.models.replenishment_request import ReplenishmentRequest
from app.models.user import User
from app.schemas.request import (
    ReplenishmentRequestCreate,
    ReplenishmentRequestResponse,
    ReplenishmentRequestReview,
)


# Creates the replenishment request API router.
router = APIRouter(
    prefix="/replenishment-requests",
    tags=["Replenishment Requests"],
)


@router.get("/", response_model=list[ReplenishmentRequestResponse])
def list_replenishment_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns requests according to the authenticated user's role."""

    # Shelf staff can view only the requests they created.
    query = db.query(ReplenishmentRequest)

    if current_user.role == "shelf_staff":
        query = query.filter(
            ReplenishmentRequest.requested_by == current_user.id
        )

    # Store staff can view requests approved or fulfilled.
    elif current_user.role == "store_staff":
        query = query.filter(
            ReplenishmentRequest.status.in_(["approved", "fulfilled"])
        )

    # Supervisors can view all requests.
    elif current_user.role != "supervisor":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view requests.",
        )

    return query.order_by(ReplenishmentRequest.id.desc()).all()


@router.post(
    "/",
    response_model=ReplenishmentRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_replenishment_request(
    request_data: ReplenishmentRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("shelf_staff")),
):
    """Creates a replenishment request for the authenticated shelf staff member."""

    # Prevent transferring stock to the same location.
    if request_data.source_location_id == request_data.destination_location_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source and destination locations must be different.",
        )

    # Create the request using the authenticated user's ID.
    new_request = ReplenishmentRequest(
        product_id=request_data.product_id,
        source_location_id=request_data.source_location_id,
        destination_location_id=request_data.destination_location_id,
        quantity=request_data.quantity,
        requested_by=current_user.id,
        status="pending",
        notes=request_data.notes,
    )

    # Save the new request.
    db.add(new_request)
    db.flush()

    # Record the initial request status in its history.
    history = RequestHistory(
        request_id=new_request.id,
        changed_by=current_user.id,
        previous_status=None,
        new_status="pending",
        comment="Request created.",
    )

    db.add(history)
    db.commit()
    db.refresh(new_request)

    return new_request


@router.post(
    "/{request_id}/approve",
    response_model=ReplenishmentRequestResponse,
)
def approve_replenishment_request(
    request_id: int,
    review_data: ReplenishmentRequestReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Approves a pending replenishment request."""

    # Find the requested record.
    replenishment_request = db.get(ReplenishmentRequest, request_id)

    if replenishment_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Replenishment request not found.",
        )

    # Only pending requests can be reviewed.
    if replenishment_request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requests can be approved.",
        )

    # Change the request status and record the reviewer.
    previous_status = replenishment_request.status
    replenishment_request.status = "approved"
    replenishment_request.reviewed_by = current_user.id

    # Record the approval in request history.
    history = RequestHistory(
        request_id=replenishment_request.id,
        changed_by=current_user.id,
        previous_status=previous_status,
        new_status="approved",
        comment=review_data.notes or "Request approved.",
    )

    db.add(history)
    db.commit()
    db.refresh(replenishment_request)

    return replenishment_request


@router.post(
    "/{request_id}/reject",
    response_model=ReplenishmentRequestResponse,
)
def reject_replenishment_request(
    request_id: int,
    review_data: ReplenishmentRequestReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("supervisor")),
):
    """Rejects a pending replenishment request."""

    # Find the requested record.
    replenishment_request = db.get(ReplenishmentRequest, request_id)

    if replenishment_request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Replenishment request not found.",
        )

    # Only pending requests can be rejected.
    if replenishment_request.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending requests can be rejected.",
        )

    # Change the request status and record the reviewer.
    previous_status = replenishment_request.status
    replenishment_request.status = "rejected"
    replenishment_request.reviewed_by = current_user.id

    # Record the rejection in request history.
    history = RequestHistory(
        request_id=replenishment_request.id,
        changed_by=current_user.id,
        previous_status=previous_status,
        new_status="rejected",
        comment=review_data.notes or "Request rejected.",
    )

    db.add(history)
    db.commit()
    db.refresh(replenishment_request)

    return replenishment_request


@router.post(
    "/{request_id}/fulfill",
    response_model=ReplenishmentRequestResponse,
)
def fulfill_replenishment_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("store_staff")),
):
    """Transfers stock for an approved replenishment request."""

    try:
        # Lock the request so another transaction cannot fulfill it simultaneously.
        replenishment_request = db.scalar(
            select(ReplenishmentRequest)
            .where(ReplenishmentRequest.id == request_id)
            .with_for_update()
        )

        if replenishment_request is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Replenishment request not found.",
            )

        # Only approved requests can be fulfilled.
        if replenishment_request.status != "approved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only approved requests can be fulfilled.",
            )

        # Retrieve and lock both stock balances in a consistent order.
        balance_statement = (
            select(StockBalance)
            .where(
                StockBalance.product_id == replenishment_request.product_id,
                StockBalance.location_id.in_([
                    replenishment_request.source_location_id,
                    replenishment_request.destination_location_id,
                ]),
            )
            .order_by(StockBalance.location_id)
            .with_for_update()
        )

        balances = db.scalars(balance_statement).all()

        # Identify the source and destination stock records.
        source_balance = next(
            (
                balance for balance in balances
                if balance.location_id == replenishment_request.source_location_id
            ),
            None,
        )

        destination_balance = next(
            (
                balance for balance in balances
                if balance.location_id == replenishment_request.destination_location_id
            ),
            None,
        )

        # Both locations must have a stock balance for this product.
        if source_balance is None or destination_balance is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stock balance is missing for the source or destination location.",
            )

        # Verify that the source location has enough stock.
        if source_balance.quantity < replenishment_request.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient stock at the source location.",
            )

        # Transfer the requested quantity between locations.
        source_balance.quantity -= replenishment_request.quantity
        destination_balance.quantity += replenishment_request.quantity

        # Mark the request as fulfilled.
        previous_status = replenishment_request.status
        replenishment_request.status = "fulfilled"

        # Record the fulfillment in request history.
        history = RequestHistory(
            request_id=replenishment_request.id,
            changed_by=current_user.id,
            previous_status=previous_status,
            new_status="fulfilled",
            comment="Stock transfer completed.",
        )

        db.add(history)

        # Commit all stock and request changes together.
        db.commit()
        db.refresh(replenishment_request)

        return replenishment_request

    except HTTPException:
        # Roll back any uncommitted changes before returning an API error.
        db.rollback()
        raise

    except SQLAlchemyError:
        # Roll back the entire transaction if a database operation fails.
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="The stock transfer could not be completed.",
        )
