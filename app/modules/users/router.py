from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import require_permission
from app.core.context import Client
from app.core.permissions import Permission
from app.modules.users.models import User
from app.modules.users.schemas import RoleRead, UserRead, UserRolesUpdate, UserStatusUpdate
from app.modules.users.service import UserServiceDep
from app.shared.schemas import BaseResponse, PageParams, page_params

router = APIRouter(tags=["Users"])


@router.get(
    "/users",
    response_model=BaseResponse[list[UserRead]],
    dependencies=[require_permission(Permission.USER_LIST)],
)
def get_users(service: UserServiceDep, page: Annotated[PageParams, Depends(page_params)]):
    users, total = service.list_users(page)
    return BaseResponse(data=users, meta=page.meta(total))


@router.put("/users/{user_id}/roles", response_model=BaseResponse[UserRead])
def set_user_roles(
    user_id: int,
    body: UserRolesUpdate,
    actor: Annotated[User, require_permission(Permission.ROLE_ASSIGN)],
    service: UserServiceDep,
    client: Client,
):
    return BaseResponse(data=service.set_roles(actor, user_id, body.roles, client))


@router.patch("/users/{user_id}/status", response_model=BaseResponse[UserRead])
def set_user_status(
    user_id: int,
    body: UserStatusUpdate,
    actor: Annotated[User, require_permission(Permission.USER_UPDATE)],
    service: UserServiceDep,
    client: Client,
):
    return BaseResponse(data=service.set_active(actor, user_id, body.is_active, client))


@router.get(
    "/roles",
    response_model=BaseResponse[list[RoleRead]],
    dependencies=[require_permission(Permission.ROLE_VIEW)],
)
def get_roles(service: UserServiceDep):
    roles = [
        RoleRead(name=role.name, permissions=sorted(p.name for p in role.permissions))
        for role in service.list_roles()
    ]
    return BaseResponse(data=roles)
