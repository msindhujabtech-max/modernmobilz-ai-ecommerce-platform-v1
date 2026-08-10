"""Unit tests: ProductService business rules (uses direct DB session, no HTTP)."""
from __future__ import annotations

import pytest

from app.core.exceptions import ConflictException, NotFoundException, ValidationException
from app.schemas.brand import BrandCreate
from app.schemas.category import CategoryCreate
from app.schemas.product import ProductCreate, ProductUpdate
from app.services.brand_service import BrandService
from app.services.category_service import CategoryService
from app.services.product_service import ProductService


@pytest.fixture()
def brand_and_category(db_session):
    brand = BrandService(db_session).create(BrandCreate(name="Apple"))
    category = CategoryService(db_session).create(CategoryCreate(name="Smartphones"))
    return brand, category


def test_create_product(db_session, brand_and_category):
    brand, category = brand_and_category
    service = ProductService(db_session)
    product = service.create(
        ProductCreate(
            sku="APL-1", name="iPhone 15", brand_id=brand.id, category_id=category.id, price="79900.00"
        )
    )
    assert product.id is not None
    assert product.active is True


def test_duplicate_sku_rejected(db_session, brand_and_category):
    brand, category = brand_and_category
    service = ProductService(db_session)
    data = ProductCreate(sku="APL-1", name="iPhone 15", brand_id=brand.id, category_id=category.id, price="79900.00")
    service.create(data)
    with pytest.raises(ConflictException):
        service.create(data)


def test_invalid_brand_rejected(db_session, brand_and_category):
    _, category = brand_and_category
    service = ProductService(db_session)
    with pytest.raises(ValidationException):
        service.create(
            ProductCreate(sku="X-1", name="X", brand_id=9999, category_id=category.id, price="100.00")
        )


def test_invalid_category_rejected(db_session, brand_and_category):
    brand, _ = brand_and_category
    service = ProductService(db_session)
    with pytest.raises(ValidationException):
        service.create(
            ProductCreate(sku="X-1", name="X", brand_id=brand.id, category_id=9999, price="100.00")
        )


def test_get_missing_product_raises_not_found(db_session):
    service = ProductService(db_session)
    with pytest.raises(NotFoundException):
        service.get(9999)


def test_update_discount_price_exceeds_price_rejected(db_session, brand_and_category):
    brand, category = brand_and_category
    service = ProductService(db_session)
    product = service.create(
        ProductCreate(sku="APL-1", name="iPhone 15", brand_id=brand.id, category_id=category.id, price="1000.00")
    )
    with pytest.raises(ValidationException):
        service.update(product.id, ProductUpdate(discount_price="2000.00"))


def test_deactivate_sets_active_false(db_session, brand_and_category):
    brand, category = brand_and_category
    service = ProductService(db_session)
    product = service.create(
        ProductCreate(sku="APL-1", name="iPhone 15", brand_id=brand.id, category_id=category.id, price="1000.00")
    )
    deactivated = service.deactivate(product.id)
    assert deactivated.active is False


def test_specifications_replaced_on_update(db_session, brand_and_category):
    brand, category = brand_and_category
    service = ProductService(db_session)
    product = service.create(
        ProductCreate(
            sku="APL-1",
            name="iPhone 15",
            brand_id=brand.id,
            category_id=category.id,
            price="1000.00",
            specifications=[{"spec_group": "Memory", "spec_key": "RAM", "spec_value": "6GB"}],
        )
    )
    assert len(product.specifications) == 1

    updated = service.update(
        product.id,
        ProductUpdate(
            specifications=[{"spec_group": "Memory", "spec_key": "Storage", "spec_value": "256GB"}]
        ),
    )
    assert len(updated.specifications) == 1
    assert updated.specifications[0].spec_key == "Storage"
