"""Import every model here so Base.metadata is complete (used by Alembic and tests)."""

from app.modules.audit.models import AuditLog
from app.modules.auth.models import LoginAttempt, RefreshToken
from app.modules.products.models import Product
from app.modules.transactions.models import Transaction, TransactionItem
from app.modules.users.models import Permission, Role, User

__all__ = [
    "AuditLog",
    "LoginAttempt",
    "Permission",
    "Product",
    "RefreshToken",
    "Role",
    "Transaction",
    "TransactionItem",
    "User",
]
