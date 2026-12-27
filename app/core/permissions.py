"""The only place permissions and built-in roles are declared. Run `seed` after editing."""

from enum import StrEnum


class Permission(StrEnum):
    PRODUCT_VIEW = "product.view"
    PRODUCT_CREATE = "product.create"
    PRODUCT_UPDATE = "product.update"
    PRODUCT_DELETE = "product.delete"
    TRANSACTION_CREATE = "transaction.create"
    TRANSACTION_VIEW_OWN = "transaction.view.own"
    TRANSACTION_VIEW_ANY = "transaction.view.any"
    USER_LIST = "user.list"
    USER_UPDATE = "user.update"
    ROLE_VIEW = "role.view"
    ROLE_ASSIGN = "role.assign"
    AUDIT_VIEW = "audit.view"


class RoleName(StrEnum):
    ADMIN = "admin"
    STAFF = "staff"
    CUSTOMER = "customer"


_CUSTOMER = {
    Permission.PRODUCT_VIEW,
    Permission.TRANSACTION_CREATE,
    Permission.TRANSACTION_VIEW_OWN,
}

ROLE_PERMISSIONS: dict[RoleName, set[Permission]] = {
    RoleName.ADMIN: set(Permission),
    RoleName.STAFF: _CUSTOMER
    | {
        Permission.PRODUCT_CREATE,
        Permission.PRODUCT_UPDATE,
        Permission.PRODUCT_DELETE,
        Permission.TRANSACTION_VIEW_ANY,
    },
    RoleName.CUSTOMER: _CUSTOMER,
}
