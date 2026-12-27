from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.permissions import RoleName
from app.modules.audit.models import AuditLog
from app.modules.auth.models import LoginAttempt
from tests.conftest import PASSWORD, Headers, MakeUser

AUTH = "/api/v1/auth"
EMAIL = "new@example.com"


def register(client: TestClient, email: str = EMAIL):
    return client.post(f"{AUTH}/register", json={"email": email, "password": PASSWORD})


def login(client: TestClient, password: str = PASSWORD, email: str = EMAIL):
    return client.post(f"{AUTH}/login", data={"username": email, "password": password})


def test_register_login_and_me(client: TestClient):
    assert register(client).status_code == 201
    token = login(client).json()["access_token"]

    me = client.get(f"{AUTH}/me", headers={"Authorization": f"Bearer {token}"}).json()["data"]

    assert me["roles"] == ["customer"]
    assert "transaction.create" in me["permissions"]
    assert "password_hash" not in me


def test_register_cannot_choose_a_role_or_reuse_an_email(client: TestClient):
    body = {"email": EMAIL, "password": PASSWORD, "roles": ["admin"]}
    assert client.post(f"{AUTH}/register", json=body).status_code == 422

    register(client)
    assert register(client, EMAIL.upper()).status_code == 409


def test_invalid_token_is_rejected(client: TestClient):
    response = client.get(f"{AUTH}/me", headers={"Authorization": "Bearer not-a-token"})

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_login_is_blocked_after_repeated_failures(client: TestClient, session: Session):
    register(client)
    for _ in range(5):
        assert login(client, "wrong-password").status_code == 401

    blocked = login(client)  # even the right password is refused while locked

    assert blocked.status_code == 429
    assert int(blocked.headers["Retry-After"]) > 0
    actions = session.scalars(select(AuditLog.action)).all()
    assert "auth.login.blocked" in actions

    past = datetime.now(UTC) - timedelta(seconds=1)
    session.execute(update(LoginAttempt).values(locked_until=past))
    session.commit()
    assert login(client).status_code == 200


def test_one_address_cannot_spray_many_accounts(client: TestClient):
    for number in range(20):
        assert login(client, email=f"user{number}@example.com").status_code == 401

    assert login(client, email="user20@example.com").status_code == 429


def test_refresh_token_rotates_and_reuse_ends_the_session(client: TestClient):
    register(client)
    first = login(client).json()["refresh_token"]
    second = client.post(f"{AUTH}/refresh", json={"refresh_token": first}).json()["refresh_token"]

    reused = client.post(f"{AUTH}/refresh", json={"refresh_token": first})
    after_reuse = client.post(f"{AUTH}/refresh", json={"refresh_token": second})

    assert first != second
    assert reused.status_code == 401
    assert after_reuse.status_code == 401


def test_logout_revokes_the_refresh_token(client: TestClient):
    register(client)
    token = login(client).json()["refresh_token"]

    assert client.post(f"{AUTH}/logout", json={"refresh_token": token}).status_code == 204
    assert client.post(f"{AUTH}/refresh", json={"refresh_token": token}).status_code == 401


@pytest.mark.parametrize("path", ["/api/v1/users", "/api/v1/roles", "/api/v1/audit-logs"])
def test_admin_endpoints(client: TestClient, admin: Headers, staff: Headers, path: str):
    assert client.get(path).status_code == 401
    assert client.get(path, headers=staff).status_code == 403
    assert client.get(path, headers=admin).status_code == 200


def test_role_change_and_deactivation_apply_immediately(
    client: TestClient, admin: Headers, make_user: MakeUser
):
    user = make_user("worker@example.com", RoleName.CUSTOMER)
    me = client.get(f"{AUTH}/me", headers=user).json()["data"]
    url = f"/api/v1/users/{me['id']}"
    product = {"barcode": "1", "name": "Tea", "price": 1}

    assert client.put(f"{url}/roles", json={"roles": ["staff"]}, headers=user).status_code == 403
    assert client.put(f"{url}/roles", json={"roles": ["staff"]}, headers=admin).status_code == 200
    assert client.post("/api/v1/products", json=product, headers=user).status_code == 201

    client.patch(f"{url}/status", json={"is_active": False}, headers=admin)
    assert client.get(f"{AUTH}/me", headers=user).status_code == 401


def test_admin_cannot_change_their_own_roles(client: TestClient, admin: Headers):
    admin_id = client.get(f"{AUTH}/me", headers=admin).json()["data"]["id"]

    response = client.put(
        f"/api/v1/users/{admin_id}/roles", json={"roles": ["customer"]}, headers=admin
    )

    assert response.status_code == 400


def test_every_route_requires_authentication_unless_public(client: TestClient):
    public = {
        "/health/live",
        "/health/ready",
        f"{AUTH}/register",
        f"{AUTH}/login",
        f"{AUTH}/refresh",
        f"{AUTH}/logout",
    }
    paths = client.get("/api/v1/openapi.json").json()["paths"]

    unprotected = []
    for path, operations in paths.items():
        if path in public:
            continue
        url = path.replace("{product_id}", "1").replace("{transaction_id}", "1")
        url = url.replace("{user_id}", "1")
        for method in operations:
            if client.request(method, url, json={}).status_code != 401:
                unprotected.append(f"{method.upper()} {path}")

    assert unprotected == []
