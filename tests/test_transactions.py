from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.permissions import RoleName
from app.modules.products.models import Product
from app.modules.transactions.models import Transaction, TransactionItem
from tests.conftest import Headers, MakeUser

URL = "/api/v1/transactions"


def add_product(session: Session) -> int:
    product = Product(barcode="111", name="Coffee", price=500)
    session.add(product)
    session.commit()
    return product.id


def test_create_saves_header_and_items(client: TestClient, session: Session, customer: Headers):
    product_id = add_product(session)

    response = client.post(
        URL, json={"items": [{"product_id": product_id, "qty": 3}]}, headers=customer
    )

    assert response.status_code == 201
    url = response.json()["data"]["url"]
    assert url == f"{URL}/{response.json()['data']['id']}"
    assert client.get(url, headers=customer).json()["data"]["total"] == 1500
    assert session.scalar(select(func.count()).select_from(TransactionItem)) == 1


def test_unknown_product_writes_nothing(client: TestClient, session: Session, customer: Headers):
    product_id = add_product(session)
    items = [{"product_id": product_id}, {"product_id": 999}]

    response = client.post(URL, json={"items": items}, headers=customer)

    assert response.status_code == 400
    assert session.scalar(select(func.count()).select_from(Transaction)) == 0


def test_only_owner_and_staff_can_see_a_transaction(
    client: TestClient, session: Session, customer: Headers, staff: Headers, make_user: MakeUser
):
    product_id = add_product(session)
    created = client.post(URL, json={"items": [{"product_id": product_id}]}, headers=customer)
    url = created.json()["data"]["url"]
    other = make_user("other@example.com", RoleName.CUSTOMER)

    assert client.get(url, headers=other).status_code == 404
    assert client.get(URL, headers=other).json()["data"] == []
    assert client.get(url, headers=staff).status_code == 200
    assert client.get(URL, headers=staff).json()["meta"]["total"] == 1


def test_health(client: TestClient):
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200
