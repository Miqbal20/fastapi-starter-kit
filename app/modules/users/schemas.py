from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.permissions import RoleName
from app.shared.schemas import RequestModel


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    is_active: bool
    roles: list[str] = Field(validation_alias="role_names")
    created_at: datetime


class CurrentUserRead(UserRead):
    permissions: list[str]


class UserRolesUpdate(RequestModel):
    roles: set[RoleName] = Field(min_length=1)


class UserStatusUpdate(RequestModel):
    is_active: bool


class RoleRead(BaseModel):
    name: str
    permissions: list[str]
