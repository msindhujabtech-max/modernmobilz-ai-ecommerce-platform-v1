"""Unit tests: Pydantic schema validation for Product (Section 10 rules)."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas.product import ProductCreate


def _base_payload(**overrides):
    payload = dict(
        sku="TEST-SKU-1",
        name="Test Product",
        brand_id=1,
        category_id=1,
        price="1000.00",
        stock_quantity=10,
    )
    payload.update(overrides)
    return payload


def test_valid_product_passes():
    product = ProductCreate(**_base_payload())
    assert product.sku == "TEST-SKU-1"
    assert product.price == 1000


def test_negative_price_rejected():
    with pytest.raises(ValidationError):
        ProductCreate(**_base_payload(price="-1.00"))


def test_negative_stock_rejected():
    with pytest.raises(ValidationError):
        ProductCreate(**_base_payload(stock_quantity=-5))


def test_negative_discount_price_rejected():
    with pytest.raises(ValidationError):
        ProductCreate(**_base_payload(discount_price="-1.00"))


def test_discount_price_greater_than_price_rejected():
    with pytest.raises(ValidationError):
        ProductCreate(**_base_payload(price="100.00", discount_price="150.00"))


def test_discount_price_equal_to_price_allowed():
    product = ProductCreate(**_base_payload(price="100.00", discount_price="100.00"))
    assert product.discount_price == product.price


def test_missing_required_field_rejected():
    payload = _base_payload()
    del payload["sku"]
    with pytest.raises(ValidationError):
        ProductCreate(**payload)


def test_empty_name_rejected():
    with pytest.raises(ValidationError):
        ProductCreate(**_base_payload(name=""))


def test_specifications_default_empty():
    product = ProductCreate(**_base_payload())
    assert product.specifications == []


def test_specifications_accepted():
    product = ProductCreate(
        **_base_payload(
            specifications=[
                {"spec_group": "Memory", "spec_key": "RAM", "spec_value": "8GB"},
            ]
        )
    )
    assert len(product.specifications) == 1
    assert product.specifications[0].spec_key == "RAM"
