"""API tests: /api/products/search endpoint."""
from __future__ import annotations

import pytest


@pytest.fixture()
def seeded_products(client):
    apple = client.post("/api/brands", json={"name": "Apple"}).json()
    samsung = client.post("/api/brands", json={"name": "Samsung"}).json()
    phones = client.post("/api/categories", json={"name": "Smartphones"}).json()

    data = [
        {"sku": "IPH-15-128", "name": "iPhone 15 128GB", "brand_id": apple["id"], "category_id": phones["id"], "price": "79900.00", "stock_quantity": 10},
        {"sku": "IPH-15-256", "name": "iPhone 15 256GB", "brand_id": apple["id"], "category_id": phones["id"], "price": "89900.00", "stock_quantity": 0},
        {"sku": "SGX-24-256", "name": "Galaxy S24 256GB", "brand_id": samsung["id"], "category_id": phones["id"], "price": "74999.00", "stock_quantity": 15},
    ]
    for p in data:
        r = client.post("/api/products", json=p)
        assert r.status_code == 201
    return {"apple": apple, "samsung": samsung, "phones": phones}


def test_search_by_keyword_matches_name(client, seeded_products):
    r = client.get("/api/products/search", params={"q": "iPhone"})
    assert r.status_code == 200
    assert r.json()["meta"]["total"] == 2


def test_search_by_keyword_matches_sku(client, seeded_products):
    r = client.get("/api/products/search", params={"q": "SGX-24"})
    assert r.json()["meta"]["total"] == 1


def test_search_by_brand(client, seeded_products):
    r = client.get("/api/products/search", params={"brand_id": seeded_products["samsung"]["id"]})
    assert r.json()["meta"]["total"] == 1


def test_search_by_category(client, seeded_products):
    r = client.get("/api/products/search", params={"category_id": seeded_products["phones"]["id"]})
    assert r.json()["meta"]["total"] == 3


def test_search_by_price_range(client, seeded_products):
    r = client.get("/api/products/search", params={"price_min": "75000", "price_max": "90000"})
    assert r.json()["meta"]["total"] == 2


def test_search_by_availability(client, seeded_products):
    r = client.get("/api/products/search", params={"in_stock": True})
    assert r.json()["meta"]["total"] == 2
    r = client.get("/api/products/search", params={"in_stock": False})
    assert r.json()["meta"]["total"] == 1


def test_search_excludes_inactive_by_default(client, seeded_products):
    r = client.get("/api/products/search", params={"q": "iPhone"})
    product_id = r.json()["items"][0]["id"]
    client.delete(f"/api/products/{product_id}")

    r = client.get("/api/products/search", params={"q": "iPhone"})
    assert r.json()["meta"]["total"] == 1


def test_search_combined_filters(client, seeded_products):
    r = client.get("/api/products/search", params={"q": "iPhone", "in_stock": True})
    assert r.json()["meta"]["total"] == 1
