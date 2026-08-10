"""Ad-hoc smoke test for the Product API (in-memory SQLite). Run manually:

    .venv\\Scripts\\python.exe scripts\\smoke_test_product.py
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

# Setup: brand + category
brand = client.post("/api/brands", json={"name": "Samsung"}).json()
category = client.post("/api/categories", json={"name": "Smartphones"}).json()

# Create product with specs
payload = {
    "sku": "SGX-256-BLK",
    "name": "Galaxy X 256GB Black",
    "description": "Flagship smartphone",
    "brand_id": brand["id"],
    "category_id": category["id"],
    "price": "79999.00",
    "discount_price": "74999.00",
    "currency": "INR",
    "stock_quantity": 50,
    "specifications": [
        {"spec_group": "Memory", "spec_key": "RAM", "spec_value": "8GB"},
        {"spec_group": "Memory", "spec_key": "Storage", "spec_value": "256GB"},
        {"spec_group": "Display", "spec_key": "Size", "spec_value": "6.7", "spec_unit": "inch"},
    ],
}
r = client.post("/api/products", json=payload)
assert r.status_code == 201, r.text
product = r.json()
assert len(product["specifications"]) == 3
print("Created product:", product["sku"], "specs:", len(product["specifications"]))

# Duplicate SKU rejected
r = client.post("/api/products", json=payload)
assert r.status_code == 409, r.text
print("Duplicate SKU rejected:", r.json())

# discount_price > price rejected at schema level (422)
bad_payload = dict(payload, sku="BAD-SKU", discount_price="999999.00")
r = client.post("/api/products", json=bad_payload)
assert r.status_code == 422, r.text
print("discount_price > price rejected:", r.json())

# negative price rejected
bad_payload2 = dict(payload, sku="BAD-SKU-2", price="-5.00")
r = client.post("/api/products", json=bad_payload2)
assert r.status_code == 422, r.text
print("negative price rejected")

# invalid brand rejected
bad_payload3 = dict(payload, sku="BAD-SKU-3", brand_id=99999)
r = client.post("/api/products", json=bad_payload3)
assert r.status_code == 422, r.text
print("invalid brand rejected:", r.json())

# get product
r = client.get(f"/api/products/{product['id']}")
assert r.status_code == 200
print("Get product OK, specs:", len(r.json()["specifications"]))

# filter by category + brand + price range
r = client.get(
    "/api/products",
    params={"category_id": category["id"], "brand_id": brand["id"], "price_min": "70000", "price_max": "80000"},
)
assert r.status_code == 200 and r.json()["meta"]["total"] == 1
print("Filter by category/brand/price OK")

# filter that excludes it
r = client.get("/api/products", params={"price_min": "100000"})
assert r.json()["meta"]["total"] == 0
print("Filter excluding product OK")

# update: replace specifications
update_payload = {"stock_quantity": 40, "specifications": [{"spec_group": "Battery", "spec_key": "Capacity", "spec_value": "5000", "spec_unit": "mAh"}]}
r = client.put(f"/api/products/{product['id']}", json=update_payload)
assert r.status_code == 200, r.text
updated = r.json()
assert updated["stock_quantity"] == 40
assert len(updated["specifications"]) == 1
print("Update (stock + replace specs) OK:", updated["specifications"])

# soft delete
r = client.delete(f"/api/products/{product['id']}")
assert r.status_code == 204
r = client.get(f"/api/products/{product['id']}")
assert r.json()["active"] is False
print("Soft delete OK")

# 404
r = client.get("/api/products/999999")
assert r.status_code == 404
print("404 for missing product OK")

print("\nALL PRODUCT SMOKE TESTS PASSED")
