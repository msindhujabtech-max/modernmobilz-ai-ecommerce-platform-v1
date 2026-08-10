"""Brand service — business logic + validation, sits between API and repository."""
from __future__ import annotations

from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.brand import Brand
from app.repositories.brand_repository import BrandRepository
from app.schemas.brand import BrandCreate, BrandUpdate


class BrandService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = BrandRepository(db)

    def get(self, brand_id: int) -> Brand:
        brand = self.repo.get(brand_id)
        if brand is None:
            raise NotFoundException(f"Brand {brand_id} was not found", code="BRAND_NOT_FOUND")
        return brand

    def list(
        self, *, active: Optional[bool] = None, page: int = 1, page_size: int = 20
    ) -> Tuple[List[Brand], int]:
        offset = (page - 1) * page_size
        return self.repo.list_filtered(active=active, offset=offset, limit=page_size)

    def create(self, data: BrandCreate) -> Brand:
        self._validate_unique_name(data.name)
        brand = Brand(
            name=data.name,
            description=data.description,
            logo_url=data.logo_url,
            active=data.active,
        )
        return self.repo.create(brand)

    def update(self, brand_id: int, data: BrandUpdate) -> Brand:
        brand = self.get(brand_id)

        if data.name is not None and data.name.lower() != brand.name.lower():
            self._validate_unique_name(data.name)
            brand.name = data.name

        if data.description is not None:
            brand.description = data.description
        if data.logo_url is not None:
            brand.logo_url = data.logo_url
        if data.active is not None:
            brand.active = data.active

        return self.repo.update(brand)

    def deactivate(self, brand_id: int) -> Brand:
        brand = self.get(brand_id)
        brand.active = False
        return self.repo.update(brand)

    def _validate_unique_name(self, name: str) -> None:
        existing = self.repo.get_by_name(name)
        if existing is not None:
            raise ConflictException(f"Brand with name '{name}' already exists", code="BRAND_NAME_EXISTS")
