from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.permissions import RoleName
from app.core.security import hash_password
from app.main import create_app
from app.modules import models  # noqa: F401
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.seed import seed_roles

PASSWORD = "correct-horse-battery"
Headers = dict[str, str]
MakeUser = Callable[[str, RoleName], Headers]


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        seed_roles(db)
        yield db
    engine.dispose()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_db] = lambda: session
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def make_user(client: TestClient, session: Session) -> MakeUser:
    """Create a user with a role and return its Authorization header."""

    def factory(email: str, role: RoleName) -> Headers:
        users = UserRepository(session)
        roles = list(users.get_roles({role.value}))
        users.add(User(email=email, password_hash=hash_password(PASSWORD), roles=roles))
        session.commit()
        response = client.post("/api/v1/auth/login", data={"username": email, "password": PASSWORD})
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return factory


@pytest.fixture
def staff(make_user: MakeUser) -> Headers:
    return make_user("staff@example.com", RoleName.STAFF)


@pytest.fixture
def customer(make_user: MakeUser) -> Headers:
    return make_user("customer@example.com", RoleName.CUSTOMER)


@pytest.fixture
def admin(make_user: MakeUser) -> Headers:
    return make_user("admin@example.com", RoleName.ADMIN)
