"""
Created at: Oct 30, 2026
Purpose: Defines API endpoints for creating, viewing, updating, and deactivating products.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)

# Creates a router for product-related API endpoints
router = APIRouter(
    prefix="/products",
    tags=["Products"],
)

@router.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    """Returns all products"""
    statement = select(Product).order_by(Product.id)
    return db.scalars(statement).all()

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Returns one product using its database ID"""
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product

@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product_data: ProductCreate, db: Session = Depends(get_db)):
    """Creates a new product"""
    product = Product(
        sku=product_data.sku,
        name=product_data.name,
        description=product_data.description,
    )

    db.add(product)

    try:
        db.commit()
        db.refresh(product)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A product with this SKU already exists"
        )

    return product

@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, product_data: ProductUpdate, db: Session = Depends(get_db)):
    """Updates the supplied fields of an existing product"""
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    update_data = product_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product

@router.delete("/{product_id}", response_model=ProductResponse)
def deactivate_product(product_id: int, db: Session = Depends(get_db)):
    """Deactivates a product without deleting its database record"""
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    product.is_active = False

    db.commit()
    db.refresh(product)

    return product