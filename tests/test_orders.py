import pytest
from jsonschema import FormatChecker, validate


@pytest.mark.contract
def test_created_order_matches_the_contract(new_order, schema):
    validate(new_order, schema("order"), format_checker=FormatChecker())


def test_order_total_is_price_times_quantity(client, alice):
    price = client.get("/products/2").json()["price_eur"]
    r = client.post("/orders", json={"product_id": 2, "quantity": 3}, headers=alice)
    assert r.status_code == 201
    assert r.json()["total_eur"] == pytest.approx(price * 3)


def test_owner_can_read_their_order(client, alice, new_order):
    r = client.get(f"/orders/{new_order['id']}", headers=alice)
    assert r.status_code == 200
    assert r.json() == new_order


@pytest.mark.auth
def test_other_users_cannot_see_the_order(client, bob, new_order):
    # 404, not 403: the API must not confirm that someone else's order id exists.
    assert client.get(f"/orders/{new_order['id']}", headers=bob).status_code == 404


@pytest.mark.negative
@pytest.mark.parametrize("payload, expected", [
    ({"product_id": 1, "quantity": 0}, 422),
    ({"product_id": 1, "quantity": 11}, 422),
    ({"product_id": 1}, 422),
    ({"quantity": 1}, 422),
    ({"product_id": 999, "quantity": 1}, 404),
    ({"product_id": 3, "quantity": 1}, 409),
])
def test_invalid_orders_are_rejected(client, alice, payload, expected):
    r = client.post("/orders", json=payload, headers=alice)
    assert r.status_code == expected, r.text


def test_same_idempotency_key_returns_the_same_order(client, alice, idempotency_key):
    headers = {**alice, "Idempotency-Key": idempotency_key}
    first = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers=headers)
    retry = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers=headers)
    assert first.status_code == 201
    assert retry.json()["id"] == first.json()["id"], "a retried request must not create a second order"


def test_different_idempotency_keys_create_different_orders(client, alice):
    a = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers={**alice, "Idempotency-Key": "k-a"})
    b = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers={**alice, "Idempotency-Key": "k-b"})
    assert a.json()["id"] != b.json()["id"]
