"""Authentication and permission dependencies. Routes are protected by declaring one of these."""

from typing import Annotated, Any

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.core.database import DbSession
from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.permissions import Permission
from app.core.security import read_access_token
from app.modules.users.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    session: DbSession, token: Annotated[str | None, Depends(oauth2_scheme)]
) -> User:
    user_id = read_access_token(token) if token else None
    # Loaded on every request, so deactivation and role changes apply immediately.
    user = session.get(User, user_id) if user_id is not None else None
    if user is None or not user.is_active:
        raise UnauthorizedError("Not authenticated")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_permission(permission: Permission) -> Any:
    def dependency(user: CurrentUser) -> User:
        if permission not in user.permissions:
            raise ForbiddenError("You do not have permission to perform this action")
        return user

    return Depends(dependency)
