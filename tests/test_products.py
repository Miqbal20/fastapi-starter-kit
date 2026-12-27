from fastapi.testclient import TestClient

from tests.conftest import Headers

URL = "/api/v1/products"
PRODUCT = {"barcode": "111", "name": "Coffee", "price": 500}


def test_create_read_update_delete(client: TestClient, staff: Headers):
    client.headers.update(staff)
    created = client.post(URL, json=PRODUCT)
    assert created.status_code == 201
    product_url = f"{URL}/{created.json()['data']['id']}"

    assert client.get(product_url).json()["data"]["name"] == "Coffee"
    assert client.put(product_url, json={"price": 700}).json()["data"]["price"] == 700
    assert client.delete(product_url).status_code == 200
    assert client.get(product_url).status_code == 404


def test_list_is_paginated(client: TestClient, staff: Headers):
    client.headers.update(staff)
    for barcode in ("1", "2", "3"):
        client.post(URL, json={**PRODUCT, "barcode": barcode})

    body = client.get(URL, params={"limit": 2}).json()

    assert len(body["data"]) == 2
    assert body["meta"] == {"limit": 2, "offset": 0, "total": 3}
    assert client.get(URL, params={"limit": 101}).status_code == 422


def test_duplicate_barcode_is_rejected_on_create_and_update(client: TestClient, staff: Headers):
    client.headers.update(staff)
    client.post(URL, json=PRODUCT)
    other = client.post(URL, json={**PRODUCT, "barcode": "222"}).json()["data"]

    assert client.post(URL, json=PRODUCT).status_code == 409
    assert client.put(f"{URL}/{other['id']}", json={"barcode": "111"}).status_code == 409
    assert client.get(URL).json()["meta"]["total"] == 2


def test_invalid_input_is_rejected_with_problem_details(client: TestClient, staff: Headers):
    client.headers.update(staff)
    response = client.post(URL, json={**PRODUCT, "price": -1, "id": 99})

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["code"] == "validation_error"
    assert response.json()["request_id"] == response.headers["X-Request-ID"]
    assert client.get(URL).json()["data"] == []


def test_update_rejects_explicit_null(client: TestClient, staff: Headers):
    client.headers.update(staff)
    product_id = client.post(URL, json=PRODUCT).json()["data"]["id"]

    assert client.put(f"{URL}/{product_id}", json={"name": None}).status_code == 422


def test_customer_can_read_but_not_write(client: TestClient, customer: Headers):
    client.headers.update(customer)

    assert client.get(URL).status_code == 200
    assert client.post(URL, json=PRODUCT).status_code == 403
    assert client.delete(f"{URL}/1").status_code == 403
    assert client.get(URL).json()["data"] == []
