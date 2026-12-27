from typing import Annotated

from fastapi import Depends

from app.core.context import ClientInfo
from app.core.database import DbSession
from app.core.errors import BadRequestError, NotFoundError
from app.core.permissions import RoleName
from app.modules.audit.service import AuditAction, record_audit
from app.modules.auth.repository import RefreshTokenRepository
from app.modules.users.models import Role, User
from app.modules.users.repository import UserRepository
from app.shared.schemas import PageParams


class UserService:
    def __init__(self, session: DbSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    def list_users(self, page: PageParams) -> tuple[list[User], int]:
        return list(self.users.list(page.limit, page.offset)), self.users.count()

    def list_roles(self) -> list[Role]:
        return list(self.users.list_roles())

    def set_roles(
        self, actor: User, user_id: int, names: set[RoleName], client: ClientInfo
    ) -> User:
        user = self._get_other_user(actor, user_id)
        roles = self.users.get_roles({name.value for name in names})
        if len(roles) != len(names):
            raise BadRequestError("Unknown role; run the seed command")
        before = user.role_names
        user.roles = list(roles)
        record_audit(
            self.session,
            AuditAction.USER_ROLES_CHANGED,
            client,
            user_id=actor.id,
            detail={"target_user_id": user.id, "before": before, "after": user.role_names},
        )
        self.session.commit()
        return user

    def set_active(self, actor: User, user_id: int, is_active: bool, client: ClientInfo) -> User:
        user = self._get_other_user(actor, user_id)
        user.is_active = is_active
        if not is_active:
            RefreshTokenRepository(self.session).revoke_user(user.id)
        record_audit(
            self.session,
            AuditAction.USER_STATUS_CHANGED,
            client,
            user_id=actor.id,
            detail={"target_user_id": user.id, "is_active": is_active},
        )
        self.session.commit()
        return user

    def _get_other_user(self, actor: User, user_id: int) -> User:
        # Blocking self-changes also guarantees that the acting admin always remains.
        if actor.id == user_id:
            raise BadRequestError("You cannot change your own roles or status")
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user


UserServiceDep = Annotated[UserService, Depends()]
