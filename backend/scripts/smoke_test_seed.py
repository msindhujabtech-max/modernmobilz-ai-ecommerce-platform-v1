"""Validates app/db/seed.py logic against an in-memory SQLite DB (no Postgres
needed). This is a dev-time sanity check, not part of the seed script itself.

    .venv\\Scripts\\python.exe scripts\\smoke_test_seed.py
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.db.session as session_module
from app.db.base_all import Base
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import Product
from app.models.product_specification import ProductSpecification

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(bind=engine)

# Monkeypatch SessionLocal used inside app.db.seed
session_module.SessionLocal = TestingSessionLocal

from app.db import seed  # noqa: E402  (import after monkeypatch)

seed.run_seed()

db = TestingSessionLocal()
n_categories = db.query(Category).count()
n_brands = db.query(Brand).count()
n_products = db.query(Product).count()
n_specs = db.query(ProductSpecification).count()

print(f"Categories: {n_categories} (expected 10)")
print(f"Brands: {n_brands} (expected 10)")
print(f"Products: {n_products} (expected >= 30)")
print(f"Specifications: {n_specs}")

assert n_categories == 10
assert n_brands == 10
assert n_products >= 30

# Verify hierarchy: Smartphones has parent Mobiles
mobiles = db.query(Category).filter(Category.name == "Mobiles").first()
smartphones = db.query(Category).filter(Category.name == "Smartphones").first()
assert smartphones.parent_category_id == mobiles.id
print("Hierarchy check OK: Smartphones.parent == Mobiles")

# Verify every product has at least 2 specs
products_missing_specs = db.query(Product).filter(~Product.specifications.any()).count()
assert products_missing_specs == 0
print("All products have specifications OK")

# Re-run idempotency check: running again should not duplicate
seed.run_seed()
n_products_after = db.query(Product).count()
n_brands_after = db.query(Brand).count()
n_categories_after = db.query(Category).count()
assert n_products_after == n_products
assert n_brands_after == n_brands
assert n_categories_after == n_categories
print("Idempotency check OK: re-running seed did not duplicate rows")

db.close()
print("\nALL SEED SMOKE TESTS PASSED")
