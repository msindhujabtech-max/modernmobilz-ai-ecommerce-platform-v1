"""API tests: Brand endpoints."""
from __future__ import annotations


def test_create_brand(client):
    r = client.post("/api/brands", json={"name": "Apple", "description": "Apple Inc."})
    assert r.status_code == 201
    assert r.json()["name"] == "Apple"


def test_create_duplicate_brand_returns_409(client):
    client.post("/api/brands", json={"name": "Apple"})
    r = client.post("/api/brands", json={"name": "Apple"})
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "BRAND_NAME_EXISTS"


def test_get_brand(client):
    created = client.post("/api/brands", json={"name": "Apple"}).json()
    r = client.get(f"/api/brands/{created['id']}")
    assert r.status_code == 200


def test_get_missing_brand_returns_404(client):
    r = client.get("/api/brands/999999")
    assert r.status_code == 404


def test_list_brands(client):
    client.post("/api/brands", json={"name": "Apple"})
    client.post("/api/brands", json={"name": "Samsung"})
    r = client.get("/api/brands")
    assert r.json()["meta"]["total"] == 2


def test_update_brand(client):
    created = client.post("/api/brands", json={"name": "Apple"}).json()
    r = client.put(f"/api/brands/{created['id']}", json={"logo_url": "https://example.com/logo.png"})
    assert r.status_code == 200
    assert r.json()["logo_url"] == "https://example.com/logo.png"


def test_delete_brand_is_soft_delete(client):
    created = client.post("/api/brands", json={"name": "Apple"}).json()
    r = client.delete(f"/api/brands/{created['id']}")
    assert r.status_code == 204
    r = client.get(f"/api/brands/{created['id']}")
    assert r.json()["active"] is False


def test_filter_brands_by_active(client):
    a = client.post("/api/brands", json={"name": "Apple"}).json()
    client.post("/api/brands", json={"name": "Samsung"})
    client.delete(f"/api/brands/{a['id']}")

    r = client.get("/api/brands", params={"active": True})
    assert r.json()["meta"]["total"] == 1
    r = client.get("/api/brands", params={"active": False})
    assert r.json()["meta"]["total"] == 1
