from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import Product 
from app.schemas import ProductCreate, ProductResponse

app = FastAPI(
    title="StockFlow API",
    description="Inventory and order management system",
    version="0.1.0"
)


@app.get("/")
def root():
    return{"message": "Welcome to StockFlow"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/version")
def get_version():
    return {"application": "stockFlow", "version": "0.1.0"}

@app.get("/products", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return db.scalars(select(Product).order_by(Product.id)).all()

@app.get("/products/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)

    if product is None:
            raise HTTPException(status_code=404, detail="Product not found")
        
    return product


@app.post("/products", status_code=201, response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        name=product.name, 
        price=product.price, 
        quantity=product.quantity
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product

@app.put("/products/{product_id}", response_model=ProductResponse)
def update_product(
        product_id: int,
        updated_product: ProductCreate,
        db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    product.name = updated_product.name
    product.price = updated_product.price
    product.quantity = updated_product.quantity

    db.commit()
    db.refresh(product)

    return product

@app.delete("/products/{product_id}")
def delete_product(
    product_id: int, 
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)


    if product is None:
            raise HTTPException(status_code=404, detail="Product not found")


    db.delete(product)
    db.commit()
    

    return {"message": "Product deleted successfully"}

