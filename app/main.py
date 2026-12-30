from fastapi import FastAPI
from app.routers import (admin, auth, cart, categories, orders, payments, products)

app = FastAPI(title="E-commrce-backend-API")

app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(cart.router)
app.include_router(categories.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(products.router)

@app.get("")
def home():
    return {"massage": "E-commerce-backend-API"}

@app.get("/")
def health():
    return {"status": "healthy"}