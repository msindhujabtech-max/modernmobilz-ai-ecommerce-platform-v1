"""Ad-hoc smoke test (not part of the pytest suite) to sanity-check the
Category/Brand API end-to-end using an in-memory SQLite DB, since no
Postgres server is available yet in this environment. Run manually:

    .venv\\Scripts\\python.exe scripts\\smoke_test_category_brand.py

This will be superseded by proper Pytest fixtures/tests in Step 9.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.base_all import Base
from app.api.deps import get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# --- Brand ---
r = client.post("/api/brands", json={"name": "Apple", "description": "Apple Inc."})
assert r.status_code == 201, r.text
brand = r.json()
print("Created brand:", brand)

r = client.post("/api/brands", json={"name": "Apple"})
assert r.status_code == 409, r.text
print("Duplicate brand rejected:", r.json())

r = client.get("/api/brands")
assert r.status_code == 200
print("List brands:", r.json())

# --- Category ---
r = client.post("/api/categories", json={"name": "Mobiles"})
assert r.status_code == 201, r.text
parent = r.json()
print("Created parent category:", parent)

r = client.post(
    "/api/categories", json={"name": "Smartphones", "parent_category_id": parent["id"]}
)
assert r.status_code == 201, r.text
child = r.json()
print("Created child category:", child)

r = client.post("/api/categories", json={"name": "Ghost", "parent_category_id": 9999})
assert r.status_code == 422, r.text
print("Invalid parent rejected:", r.json())

r = client.get(f"/api/categories/{child['id']}")
assert r.status_code == 200
print("Get category:", r.json())

r = client.put(f"/api/categories/{child['id']}", json={"description": "Updated desc"})
assert r.status_code == 200
print("Updated category:", r.json())

r = client.delete(f"/api/categories/{child['id']}")
assert r.status_code == 204
print("Deactivated category (soft delete) OK")

r = client.get(f"/api/categories/{child['id']}")
assert r.json()["active"] is False
print("Confirmed active=False after soft delete")

r = client.get("/api/categories/999999")
assert r.status_code == 404
print("404 for missing category:", r.json())

print("\nALL SMOKE TESTS PASSED")
