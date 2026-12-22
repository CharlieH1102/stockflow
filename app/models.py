from datetime import datetime
from decimal import Decimal


from sqlalchemy import (Integer,
    String,
    Numeric,
    CheckConstraint,
    UniqueConstraint, 
    ForeignKey,
    DateTime, 
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    sku: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    reorder_level: Mapped[int] = mapped_column(
        Integer, nullable=False, default=10, server_default="10"
    )

    __table_args__ = (
        CheckConstraint("price > 0", name="check_price"),
        CheckConstraint("quantity >= 0", name="check_quantity"),
        CheckConstraint("reorder_level >= 0", name="check_reorder_level"),
        UniqueConstraint("sku", name="uq_products_sku"),
    )

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int | None] = mapped_column(
    ForeignKey("users.id", name="fk_orders_user_id"),
    nullable=True,
    index=True
    )

    customer_name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order"
    )

    __table_args__ = (
        CheckConstraint(
            "total_amount >= 0",
            name="check_order_total"
        ),
    )

class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"),
        nullable=False,
        index=True
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    quantity: Mapped[Decimal] = mapped_column(
        Integer, nullable=False
    )

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    order: Mapped["Order"] = relationship(
        back_populates="items"
    )

    product: Mapped["Product"] = relationship()

    __table_args__ = ( 
        CheckConstraint(
            "quantity > 0", 
            name="check_order_item_quantity"
        ),
        CheckConstraint(
            "unit_price > 0",
            name="check_order_item_price"
        ),
        UniqueConstraint(
            "order_id", "product_id",
            name="uq_order_product"
        ),
    )

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )



    username: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="customer",
        server_default="customer"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint("username", name="uq_users_username"),
        CheckConstraint(
            "role IN ('admin', 'customer')",
            name="check_user_role"
        ),
    )