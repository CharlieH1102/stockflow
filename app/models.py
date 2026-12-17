from sqlalchemy import Integer, String, Numeric, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal
from app.database import Base
from sqlalchemy import Integer, String, Numeric, CheckConstraint, UniqueConstraint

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