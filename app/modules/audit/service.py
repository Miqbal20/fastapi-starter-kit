from enum import StrEnum
from typing import Any

import structlog
from sqlalchemy.orm import Session

from app.core.context import ClientInfo
from app.modules.audit.models import AuditLog

logger = structlog.get_logger("app.audit")


class AuditAction(StrEnum):
    REGISTER = "auth.register"
    LOGIN_SUCCEEDED = "auth.login.succeeded"
    LOGIN_FAILED = "auth.login.failed"
    LOGIN_BLOCKED = "auth.login.blocked"
    LOGOUT = "auth.logout"
    REFRESH_REUSED = "auth.refresh.reused"
    USER_ROLES_CHANGED = "user.roles.changed"
    USER_STATUS_CHANGED = "user.status.changed"


def record_audit(
    session: Session,
    action: AuditAction,
    client: ClientInfo,
    user_id: int | None = None,
    detail: dict[str, Any] | None = None,
) -> None:
    """Add to the session; the caller commits it with the change it describes."""
    session.add(
        AuditLog(
            action=action.value,
            user_id=user_id,
            ip=client.ip,
            request_id=client.request_id,
            detail=detail,
        )
    )
    # Detail stays out of the log file because it can contain email addresses.
    logger.info("audit", action=action.value, user_id=user_id, ip=client.ip)
