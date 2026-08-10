"""Category service — business logic + validation, sits between API and repository."""
from __future__ import annotations

from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException, ValidationException
from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CategoryRepository(db)

    def get(self, category_id: int) -> Category:
        category = self.repo.get(category_id)
        if category is None:
            raise NotFoundException(f"Category {category_id} was not found", code="CATEGORY_NOT_FOUND")
        return category

    def list(
        self,
        *,
        parent_category_id: Optional[int] = None,
        active: Optional[bool] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Category], int]:
        offset = (page - 1) * page_size
        return self.repo.list_filtered(
            parent_category_id=parent_category_id, active=active, offset=offset, limit=page_size
        )

    def create(self, data: CategoryCreate) -> Category:
        self._validate_unique_name(data.name)
        if data.parent_category_id is not None:
            self._validate_parent_exists(data.parent_category_id)

        category = Category(
            name=data.name,
            description=data.description,
            parent_category_id=data.parent_category_id,
            active=data.active,
        )
        return self.repo.create(category)

    def update(self, category_id: int, data: CategoryUpdate) -> Category:
        category = self.get(category_id)

        if data.name is not None and data.name.lower() != category.name.lower():
            self._validate_unique_name(data.name)
            category.name = data.name

        if data.parent_category_id is not None:
            if data.parent_category_id == category_id:
                raise ValidationException(
                    "A category cannot be its own parent", code="INVALID_PARENT_CATEGORY"
                )
            self._validate_parent_exists(data.parent_category_id)
            category.parent_category_id = data.parent_category_id

        if data.description is not None:
            category.description = data.description
        if data.active is not None:
            category.active = data.active

        return self.repo.update(category)

    def deactivate(self, category_id: int) -> Category:
        """Soft delete: categories with existing products/children are protected by
        FK RESTRICT anyway, but we deactivate rather than hard-delete by default."""
        category = self.get(category_id)
        category.active = False
        return self.repo.update(category)

    def _validate_unique_name(self, name: str) -> None:
        existing = self.repo.get_by_name(name)
        if existing is not None:
            raise ConflictException(
                f"Category with name '{name}' already exists", code="CATEGORY_NAME_EXISTS"
            )

    def _validate_parent_exists(self, parent_category_id: int) -> None:
        parent = self.repo.get(parent_category_id)
        if parent is None:
            raise ValidationException(
                f"Parent category {parent_category_id} does not exist", code="INVALID_PARENT_CATEGORY"
            )
