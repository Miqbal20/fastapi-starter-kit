from fastapi import APIRouter

from app.modules.audit.router import router as audit_router
from app.modules.auth.router import router as auth_router
from app.modules.products.router import router as products_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router

router = APIRouter(prefix="/api/v1")
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(audit_router)
router.include_router(products_router)
router.include_router(transactions_router)
