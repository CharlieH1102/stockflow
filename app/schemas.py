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
