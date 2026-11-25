import pytest
from jsonschema import FormatChecker, validate


@pytest.mark.contract
def test_every_product_matches_the_contract(client, schema):
    r = client.get("/products")
    assert r.status_code == 200
    products = r.json()
    assert products, "catalog should not be empty"
    for p in products:
        validate(p, schema("product"), format_checker=FormatChecker())


@pytest.mark.parametrize("product_id", [1, 2, 3])
def test_product_by_id(client, product_id):
    r = client.get(f"/products/{product_id}")
    assert r.status_code == 200
    assert r.json()["id"] == product_id


@pytest.mark.negative
@pytest.mark.parametrize("product_id, expected", [(999, 404), ("abc", 422), (-1, 404)])
def test_product_lookup_errors(client, product_id, expected):
    assert client.get(f"/products/{product_id}").status_code == expected


@pytest.mark.parametrize("in_stock", [True, False])
def test_stock_filter_returns_only_matching_products(client, in_stock):
    r = client.get("/products", params={"in_stock": str(in_stock).lower()})
    assert r.status_code == 200
    assert r.json(), "filter should match at least one product"
    assert all(p["in_stock"] is in_stock for p in r.json())
