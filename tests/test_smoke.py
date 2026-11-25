import pytest

pytestmark = pytest.mark.smoke


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_products_respond_within_budget(client):
    r = client.get("/products")
    assert r.status_code == 200
    assert r.elapsed.total_seconds() < 0.5, f"/products took {r.elapsed.total_seconds():.3f}s"
