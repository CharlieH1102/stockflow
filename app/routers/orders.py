from decimal import Decimal

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Product, Order, OrderItem, User
from app.schemas import OrderCreate, OrderResponse
from app.dependencies import get_current_user


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

@router.post("", status_code=201, response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product_ids = [item.product_id for item in order_data.items]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate products in order"
        )

    try: 
        statement = (
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
            .with_for_update()
        )

        products = db.scalars(statement).all()
        product_map = {product.id: product for product in products}
    
        new_order = Order(
            customer_name=current_user.username,
            user_id=current_user.id,
            total_amount=Decimal("0.00")
        )

        total = Decimal("0.00")

        for item in order_data.items:
            product = product_map.get(item.product_id)

            if product is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {item.product_id} not found"
                )

            if product.quantity < item.quantity:
                raise HTTPException(
                    status_code=409,
                    detail=f"Insufficient stock for {product.name}"
                )

            product.quantity -= item.quantity

            order_item = OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price
            )

            new_order.items.append(order_item)

            total += product.price * item.quantity

        new_order.total_amount = total

        db.add(new_order)
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(new_order)

    return new_order


@router.get("", response_model=list[OrderResponse])
def get_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = select(Order).options(
        selectinload(Order.items)
    )

    if current_user.role != "admin":
        statement = statement.where(
            Order.user_id == current_user.id
        )

    statement = (
        statement
        .order_by(Order.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()



@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if (
        current_user.role != "admin"
        and order.user_id != current_user.id
    ):
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order
