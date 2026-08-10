"""API tests: Product endpoints."""
from __future__ import annotations

import pytest


@pytest.fixture()
def brand_and_category(client):
    brand = client.post("/api/brands", json={"name": "Apple"}).json()
    category = client.post("/api/categories", json={"name": "Smartphones"}).json()
    return brand, category


def _product_payload(brand, category, **overrides):
    payload = dict(
        sku="APL-IP15-128",
        name="iPhone 15 128GB",
        brand_id=brand["id"],
        category_id=category["id"],
        price="79900.00",
        discount_price="76900.00",
        stock_quantity=25,
        specifications=[
            {"spec_group": "Memory", "spec_key": "RAM", "spec_value": "6GB"},
            {"spec_group": "Memory", "spec_key": "Storage", "spec_value": "128GB"},
        ],
    )
    payload.update(overrides)
    return payload


def test_create_product(client, brand_and_category):
    brand, category = brand_and_category
    r = client.post("/api/products", json=_product_payload(brand, category))
    assert r.status_code == 201
    body = r.json()
    assert body["sku"] == "APL-IP15-128"
    assert len(body["specifications"]) == 2


def test_create_duplicate_sku_returns_409(client, brand_and_category):
    brand, category = brand_and_category
    client.post("/api/products", json=_product_payload(brand, category))
    r = client.post("/api/products", json=_product_payload(brand, category))
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "PRODUCT_SKU_EXISTS"


def test_negative_price_returns_422(client, brand_and_category):
    brand, category = brand_and_category
    r = client.post("/api/products", json=_product_payload(brand, category, price="-1.00"))
    assert r.status_code == 422


def test_discount_price_exceeds_price_returns_422(client, brand_and_category):
    brand, category = brand_and_category
    r = client.post(
        "/api/products", json=_product_payload(brand, category, price="100.00", discount_price="200.00")
    )
    assert r.status_code == 422


def test_invalid_brand_returns_422(client, brand_and_category):
    _, category = brand_and_category
    r = client.post(
        "/api/products", json=_product_payload({"id": 9999}, category, sku="X-1")
    )
    assert r.status_code == 422


def test_get_product(client, brand_and_category):
    brand, category = brand_and_category
    created = client.post("/api/products", json=_product_payload(brand, category)).json()
    r = client.get(f"/api/products/{created['id']}")
    assert r.status_code == 200
    assert r.json()["sku"] == "APL-IP15-128"


def test_get_missing_product_returns_404(client):
    r = client.get("/api/products/999999")
    assert r.status_code == 404


def test_list_products_with_filters(client, brand_and_category):
    brand, category = brand_and_category
    client.post("/api/products", json=_product_payload(brand, category))

    r = client.get("/api/products", params={"category_id": category["id"], "brand_id": brand["id"]})
    assert r.json()["meta"]["total"] == 1

    r = client.get("/api/products", params={"price_min": "100000"})
    assert r.json()["meta"]["total"] == 0


def test_update_product(client, brand_and_category):
    brand, category = brand_and_category
    created = client.post("/api/products", json=_product_payload(brand, category)).json()
    r = client.put(f"/api/products/{created['id']}", json={"stock_quantity": 5})
    assert r.status_code == 200
    assert r.json()["stock_quantity"] == 5


def test_delete_product_is_soft_delete(client, brand_and_category):
    brand, category = brand_and_category
    created = client.post("/api/products", json=_product_payload(brand, category)).json()
    r = client.delete(f"/api/products/{created['id']}")
    assert r.status_code == 204
    r = client.get(f"/api/products/{created['id']}")
    assert r.json()["active"] is False
