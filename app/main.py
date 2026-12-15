from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="StockFlow API",
    description="Inventory and order management system",
    version="0.1.0"
)

class ProductCreate(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0)

products = [
    {"id": 1, "name": "Keyboard", "price": 49.99, "quantity": 25}, 
    {"id": 2, "name": "Mouse", "price": 24.99, "quantity": 40},
    {"id": 3, "name": "Monitor", "price": 199.99, "quantity": 15}
]

@app.get("/")
def root():
    return{"message": "Welcome to StockFlow"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/version")
def get_version():
    return {"application": "stockFlow", "version": "0.1.0"}

@app.get("/products")
def get_products():
    return products

@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

            
    raise HTTPException(status_code=404, detail="Product not found")

@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    new_product = {
        "id": max((p["id"] for p in products), default=0) + 1,
        "name": product.name, 
        "price": product.price, 
        "quantity": product.quantity
    }

    products.append(new_product)

    return new_product

@app.put("/products/{product_id}")
def update_product(product_id: int, updated_product: ProductCreate):
    for product in products:
        if product["id"] == product_id:
            product["name"] = updated_product.name
            product["price"] = updated_product.price
            product["quantity"] = updated_product.quantity

            return product

    raise HTTPException(status_code=404, detail="Product not found")

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            products.remove(product)

            return {"message": "Product deleted successfully"}

    raise HTTPException(status_code=404, detail="Product not found")