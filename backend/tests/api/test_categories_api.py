"""API tests: Category endpoints."""
from __future__ import annotations


def test_create_category(client):
    r = client.post("/api/categories", json={"name": "Mobiles"})
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "Mobiles"
    assert body["active"] is True


def test_create_duplicate_category_returns_409(client):
    client.post("/api/categories", json={"name": "Mobiles"})
    r = client.post("/api/categories", json={"name": "Mobiles"})
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "CATEGORY_NAME_EXISTS"


def test_create_category_invalid_parent_returns_422(client):
    r = client.post("/api/categories", json={"name": "Smartphones", "parent_category_id": 9999})
    assert r.status_code == 422


def test_get_category(client):
    created = client.post("/api/categories", json={"name": "Mobiles"}).json()
    r = client.get(f"/api/categories/{created['id']}")
    assert r.status_code == 200
    assert r.json()["id"] == created["id"]


def test_get_missing_category_returns_404(client):
    r = client.get("/api/categories/999999")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "CATEGORY_NOT_FOUND"


def test_list_categories_pagination(client):
    for name in ["Mobiles", "Tablets", "Laptops"]:
        client.post("/api/categories", json={"name": name})
    r = client.get("/api/categories", params={"page": 1, "page_size": 2})
    assert r.status_code == 200
    body = r.json()
    assert body["meta"]["total"] == 3
    assert len(body["items"]) == 2


def test_update_category(client):
    created = client.post("/api/categories", json={"name": "Mobiles"}).json()
    r = client.put(f"/api/categories/{created['id']}", json={"description": "Phones and tablets"})
    assert r.status_code == 200
    assert r.json()["description"] == "Phones and tablets"


def test_delete_category_is_soft_delete(client):
    created = client.post("/api/categories", json={"name": "Mobiles"}).json()
    r = client.delete(f"/api/categories/{created['id']}")
    assert r.status_code == 204
    r = client.get(f"/api/categories/{created['id']}")
    assert r.json()["active"] is False


def test_hierarchical_category(client):
    parent = client.post("/api/categories", json={"name": "Mobiles"}).json()
    child = client.post(
        "/api/categories", json={"name": "Smartphones", "parent_category_id": parent["id"]}
    ).json()
    assert child["parent_category_id"] == parent["id"]

    r = client.get("/api/categories", params={"parent_category_id": parent["id"]})
    assert r.json()["meta"]["total"] == 1
