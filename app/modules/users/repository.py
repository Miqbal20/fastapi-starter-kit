from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.users.models import Role, User


class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email))

    def list(self, limit: int, offset: int) -> Sequence[User]:
        statement = select(User).order_by(User.id).limit(limit).offset(offset)
        return self.session.scalars(statement).all()

    def count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(User)) or 0

    def add(self, user: User) -> None:
        self.session.add(user)

    def get_roles(self, names: set[str]) -> Sequence[Role]:
        return self.session.scalars(select(Role).where(Role.name.in_(names))).all()

    def list_roles(self) -> Sequence[Role]:
        return self.session.scalars(select(Role).order_by(Role.name)).all()
