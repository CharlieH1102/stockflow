from fastapi import FastAPI
from app.routers import products, orders


app = FastAPI(
    title="StockFlow API",
    description="Inventory and order management system",
    version="0.1.0"
)

app.include_router(products.router)
app.include_router(orders.router)

@app.get("/")
def root():
    return{"message": "Welcome to StockFlow"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/version")
def get_version():
    return {"application": "stockFlow", "version": "0.1.0"}

