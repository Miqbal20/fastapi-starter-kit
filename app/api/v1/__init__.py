from fastapi import APIRouter
from app.api.v1.products import router as products_router
from app.api.v1.transactions import router as transactions_router

api_router = APIRouter()

api_router.include_router(products_router, prefix="/products", tags=["Products"])
api_router.include_router(transactions_router, prefix="/transactions", tags=["Transactions"])
