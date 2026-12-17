from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    quantity: int = Field(ge=0)
    sku: str = Field(min_length=1, max_length=50)
    reorder_level: int = Field(default=10, ge=0)

    model_config = ConfigDict(str_strip_whitespace=True)


class ProductResponse(ProductCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class OrderItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=1000)


class OrderCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    items: list[OrderItemCreate] = Field(min_length=1, max_length=100)

    model_config = ConfigDict(str_strip_whitespace=True)

class OrderItemResponse(OrderItemCreate):
    id: int
    unit_price: Decimal
    
    model_config = ConfigDict(from_attributes=True)

class OrderResponse(BaseModel):
    id: int
    customer_name: str
    total_amount: Decimal
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)