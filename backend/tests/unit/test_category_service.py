"""Unit tests: CategoryService business rules (uses direct DB session, no HTTP)."""
from __future__ import annotations

import pytest

from app.core.exceptions import ConflictException, NotFoundException, ValidationException
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.services.category_service import CategoryService


def test_create_category(db_session):
    service = CategoryService(db_session)
    category = service.create(CategoryCreate(name="Mobiles"))
    assert category.id is not None
    assert category.active is True


def test_duplicate_name_rejected(db_session):
    service = CategoryService(db_session)
    service.create(CategoryCreate(name="Mobiles"))
    with pytest.raises(ConflictException):
        service.create(CategoryCreate(name="Mobiles"))


def test_duplicate_name_case_insensitive_rejected(db_session):
    service = CategoryService(db_session)
    service.create(CategoryCreate(name="Mobiles"))
    with pytest.raises(ConflictException):
        service.create(CategoryCreate(name="mobiles"))


def test_invalid_parent_rejected(db_session):
    service = CategoryService(db_session)
    with pytest.raises(ValidationException):
        service.create(CategoryCreate(name="Smartphones", parent_category_id=9999))


def test_valid_parent_hierarchy(db_session):
    service = CategoryService(db_session)
    parent = service.create(CategoryCreate(name="Mobiles"))
    child = service.create(CategoryCreate(name="Smartphones", parent_category_id=parent.id))
    assert child.parent_category_id == parent.id


def test_get_missing_category_raises_not_found(db_session):
    service = CategoryService(db_session)
    with pytest.raises(NotFoundException):
        service.get(9999)


def test_category_cannot_be_own_parent(db_session):
    service = CategoryService(db_session)
    category = service.create(CategoryCreate(name="Mobiles"))
    with pytest.raises(ValidationException):
        service.update(category.id, CategoryUpdate(parent_category_id=category.id))


def test_deactivate_sets_active_false(db_session):
    service = CategoryService(db_session)
    category = service.create(CategoryCreate(name="Mobiles"))
    deactivated = service.deactivate(category.id)
    assert deactivated.active is False
