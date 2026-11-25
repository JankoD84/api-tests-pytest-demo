import pytest

pytestmark = pytest.mark.auth


def test_valid_credentials_return_a_bearer_token(client):
    r = client.post("/auth/token", json={"username": "alice", "password": "alice-pass"})
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert len(body["access_token"]) >= 20


@pytest.mark.negative
@pytest.mark.parametrize("creds", [
    {"username": "alice", "password": "wrong"},
    {"username": "nobody", "password": "alice-pass"},
])
def test_wrong_credentials_are_rejected(client, creds):
    assert client.post("/auth/token", json=creds).status_code == 401


@pytest.mark.negative
@pytest.mark.parametrize("headers", [
    {},
    {"Authorization": "Bearer not-a-real-token"},
    {"Authorization": "Basic YWxpY2U6YWxpY2UtcGFzcw=="},
])
def test_orders_require_a_valid_bearer_token(client, headers):
    r = client.post("/orders", json={"product_id": 1, "quantity": 1}, headers=headers)
    assert r.status_code == 401
