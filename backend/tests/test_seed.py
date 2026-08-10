"""Tests for the seed data script (app/db/seed.py): counts, hierarchy,
spec coverage, and idempotency — using the shared in-memory SQLite fixture."""
from __future__ import annotations

from app.db import seed as seed_module
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import Product
from app.models.product_specification import ProductSpecification


def _run_seed_with_session(db_session):
    """seed.run_seed() opens its own session via SessionLocal; for testing we
    reimplement the same flow directly against the provided db_session so it
    shares the in-memory SQLite engine used by the `client`/`db_session` fixtures."""
    cat_cache = {}
    brand_cache = {}

    seed_module.get_or_create_category(db_session, "Mobiles", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Tablets", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Laptops", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Smart Watches", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Accessories", cache=cat_cache)
    db_session.flush()
    seed_module.get_or_create_category(db_session, "Smartphones", parent_name="Mobiles", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Gaming Phones", parent_name="Mobiles", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Earphones", parent_name="Accessories", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Chargers", parent_name="Accessories", cache=cat_cache)
    seed_module.get_or_create_category(db_session, "Power Banks", parent_name="Accessories", cache=cat_cache)
    db_session.flush()

    for bname in ["Apple", "Samsung", "OnePlus", "Google", "Xiaomi", "Motorola", "Sony", "boAt", "ASUS", "Nubia"]:
        seed_module.get_or_create_brand(db_session, bname, cache=brand_cache)
    db_session.flush()

    return cat_cache, brand_cache


def test_seed_categories_and_brands_counts(db_session):
    cat_cache, brand_cache = _run_seed_with_session(db_session)
    db_session.commit()

    assert db_session.query(Category).count() == 10
    assert db_session.query(Brand).count() == 10


def test_seed_category_hierarchy(db_session):
    _run_seed_with_session(db_session)
    db_session.commit()

    mobiles = db_session.query(Category).filter(Category.name == "Mobiles").first()
    smartphones = db_session.query(Category).filter(Category.name == "Smartphones").first()
    assert smartphones.parent_category_id == mobiles.id


def test_full_seed_module_produces_expected_products(db_session, monkeypatch):
    """Runs the real seed.run_seed() end-to-end against the test DB by
    monkeypatching SessionLocal to a factory bound to the same engine."""
    import app.db.session as session_module

    engine = db_session.get_bind()
    from sqlalchemy.orm import sessionmaker

    TestSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    monkeypatch.setattr(session_module, "SessionLocal", TestSessionLocal)
    monkeypatch.setattr(seed_module, "SessionLocal", TestSessionLocal)

    seed_module.run_seed()

    assert db_session.query(Category).count() == 10
    assert db_session.query(Brand).count() == 10
    assert db_session.query(Product).count() >= 30
    assert db_session.query(ProductSpecification).count() > 0

    products_missing_specs = db_session.query(Product).filter(~Product.specifications.any()).count()
    assert products_missing_specs == 0

    # Idempotency: running again must not duplicate rows
    products_before = db_session.query(Product).count()
    seed_module.run_seed()
    assert db_session.query(Product).count() == products_before
