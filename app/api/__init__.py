from fastapi import APIRouter
from app.api.v1 import api_router

# The main router that gathers everything
router = APIRouter()
router.include_router(api_router, prefix="/v1")
