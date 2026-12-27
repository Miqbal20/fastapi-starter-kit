from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select

from app.api.deps import require_permission
from app.core.database import DbSession
from app.core.permissions import Permission
from app.modules.audit.models import AuditLog
from app.shared.schemas import BaseResponse, PageParams, page_params

router = APIRouter(prefix="/audit-logs", tags=["Audit"])


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    action: str
    user_id: int | None
    ip: str
    request_id: str | None
    detail: dict[str, Any] | None


@router.get(
    "",
    response_model=BaseResponse[list[AuditLogRead]],
    dependencies=[require_permission(Permission.AUDIT_VIEW)],
)
def get_audit_logs(session: DbSession, page: Annotated[PageParams, Depends(page_params)]):
    statement = select(AuditLog).order_by(AuditLog.id.desc()).limit(page.limit).offset(page.offset)
    total = session.scalar(select(func.count()).select_from(AuditLog)) or 0
    return BaseResponse(data=session.scalars(statement).all(), meta=page.meta(total))
