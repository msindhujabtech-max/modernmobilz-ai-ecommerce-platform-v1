"""Ad-hoc smoke test for /api/products/search (in-memory SQLite). Run manually:

    .venv\\Scripts\\python.exe scripts\\smoke_test_search.py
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

brand_apple = client.post("/api/brands", json={"name": "Apple"}).json()
brand_samsung = client.post("/api/brands", json={"name": "Samsung"}).json()
cat_phones = client.post("/api/categories", json={"name": "Smartphones"}).json()

products = [
    {"sku": "IPH-15-128", "name": "iPhone 15 128GB", "brand_id": brand_apple["id"], "category_id": cat_phones["id"], "price": "79900.00", "stock_quantity": 10},
    {"sku": "IPH-15-256", "name": "iPhone 15 256GB", "brand_id": brand_apple["id"], "category_id": cat_phones["id"], "price": "89900.00", "stock_quantity": 0},
    {"sku": "SGX-24-256", "name": "Galaxy S24 256GB", "brand_id": brand_samsung["id"], "category_id": cat_phones["id"], "price": "74999.00", "stock_quantity": 15},
]
for p in products:
    r = client.post("/api/products", json=p)
    assert r.status_code == 201, r.text

# keyword search matches name
r = client.get("/api/products/search", params={"q": "iPhone"})
assert r.status_code == 200
data = r.json()
assert data["meta"]["total"] == 2, data
print("Keyword search 'iPhone' ->", data["meta"]["total"], "results")

# keyword search matches SKU
r = client.get("/api/products/search", params={"q": "SGX-24"})
assert r.json()["meta"]["total"] == 1
print("Keyword search by SKU fragment OK")

# brand filter
r = client.get("/api/products/search", params={"brand_id": brand_samsung["id"]})
assert r.json()["meta"]["total"] == 1
print("Brand filter OK")

# category filter
r = client.get("/api/products/search", params={"category_id": cat_phones["id"]})
assert r.json()["meta"]["total"] == 3
print("Category filter OK")

# price range
r = client.get("/api/products/search", params={"price_min": "75000", "price_max": "90000"})
assert r.json()["meta"]["total"] == 2  # iPhone 15 256GB + Galaxy S24? -> check: 74999 excluded, 79900 & 89900 included
print("Price range filter OK:", r.json()["meta"]["total"])

# availability filter (in_stock)
r = client.get("/api/products/search", params={"in_stock": True})
assert r.json()["meta"]["total"] == 2
print("In-stock filter OK")

r = client.get("/api/products/search", params={"in_stock": False})
assert r.json()["meta"]["total"] == 1
print("Out-of-stock filter OK")

# combined: keyword + brand + in_stock
r = client.get("/api/products/search", params={"q": "iPhone", "in_stock": True})
assert r.json()["meta"]["total"] == 1
print("Combined keyword + in_stock filter OK")

# search excludes inactive by default
deactivate_target = products[0]["sku"]
prod = client.get("/api/products/search", params={"q": "IPH-15-128"}).json()["items"][0]
client.delete(f"/api/products/{prod['id']}")
r = client.get("/api/products/search", params={"q": "iPhone"})
assert r.json()["meta"]["total"] == 1  # only the 256GB one remains active
print("Search excludes deactivated products by default OK")

print("\nALL SEARCH SMOKE TESTS PASSED")
