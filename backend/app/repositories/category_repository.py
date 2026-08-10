"""Category repository — query methods beyond the generic base."""
from __future__ import annotations

from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Category)

    def get_by_name(self, name: str) -> Optional[Category]:
        stmt = select(Category).where(func.lower(Category.name) == name.lower())
        return self.db.execute(stmt).scalars().first()

    def list_filtered(
        self,
        *,
        parent_category_id: Optional[int] = None,
        active: Optional[bool] = None,
        offset: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Category], int]:
        stmt = select(Category)
        count_stmt = select(func.count()).select_from(Category)

        if parent_category_id is not None:
            stmt = stmt.where(Category.parent_category_id == parent_category_id)
            count_stmt = count_stmt.where(Category.parent_category_id == parent_category_id)
        if active is not None:
            stmt = stmt.where(Category.active == active)
            count_stmt = count_stmt.where(Category.active == active)

        stmt = stmt.order_by(Category.name).offset(offset).limit(limit)

        items = list(self.db.execute(stmt).scalars().all())
        total = self.db.execute(count_stmt).scalar_one()
        return items, total
