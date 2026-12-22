from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError

from app.dependencies import get_current_user, require_admin
from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductResponse


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.get("", response_model=list[ProductResponse], dependencies=[Depends(get_current_user)])
def get_products(
    search: str | None = None,
    low_stock: bool = False,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = select(Product)

    if search:
        statement = statement.where(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.sku.ilike(f"%{search}%")
            )
        )
    
    if low_stock:
        statement = statement.where(
            Product.quantity <= Product.reorder_level
        )

    statement = statement.order_by(Product.id)
    statement = statement.offset(skip).limit(limit)


    return db.scalars(statement).all()

@router.get("/{product_id}", response_model=ProductResponse, dependencies=[Depends(get_current_user)])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)

    if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        
    return product


@router.post("", status_code=201, response_model=ProductResponse, dependencies=[Depends(require_admin)])
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        name=product.name, 
        price=product.price, 
        quantity=product.quantity,
        sku=product.sku,
        reorder_level=product.reorder_level
    )
    try:
        db.add(new_product)
        db.commit()
    except IntegrityError as error:
        db.rollback()

        if error.orig.sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail="SKU already exists"
        )

        raise


    db.refresh(new_product)

    return new_product

@router.put("/{product_id}", response_model=ProductResponse, dependencies=[Depends(require_admin)])
def update_product(
        product_id: int,
        updated_product: ProductCreate,
        db: Session = Depends(get_db)
):
    product = db.get(Product, product_id, with_for_update=True)

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = updated_product.name
    product.price = updated_product.price
    product.quantity = updated_product.quantity
    product.sku = updated_product.sku
    product.reorder_level = updated_product.reorder_level

    try:
        db.commit()
    except IntegrityError as error:
        db.rollback

        if error.orig.sqlstate == "23505":
            raise HTTPException(
                status_code=409,
                detail="SKU already exists"
            )

        raise
    db.refresh(product)

    return product

@router.delete("/{product_id}", dependencies=[Depends(require_admin)])
def delete_product(
    product_id: int, 
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)


    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    try:
        db.delete(product)
        db.commit()
    
    except IntegrityError as error:
        db.rollback()

        if error.orig.sqlstate == "23503":
            raise HTTPException(
                status_code=409,
                detail="Cannot delete a product associated with existing orders"
            )

        raise

    return {"message": "Product deleted successfully"}

