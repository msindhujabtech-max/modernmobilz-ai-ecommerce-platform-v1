"""Brand repository — query methods beyond the generic base."""
from __future__ import annotations

from typing import List, Optional, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.repositories.base import BaseRepository


class BrandRepository(BaseRepository[Brand]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Brand)

    def get_by_name(self, name: str) -> Optional[Brand]:
        stmt = select(Brand).where(func.lower(Brand.name) == name.lower())
        return self.db.execute(stmt).scalars().first()

    def list_filtered(
        self,
        *,
        active: Optional[bool] = None,
        offset: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Brand], int]:
        stmt = select(Brand)
        count_stmt = select(func.count()).select_from(Brand)

        if active is not None:
            stmt = stmt.where(Brand.active == active)
            count_stmt = count_stmt.where(Brand.active == active)

        stmt = stmt.order_by(Brand.name).offset(offset).limit(limit)

        items = list(self.db.execute(stmt).scalars().all())
        total = self.db.execute(count_stmt).scalar_one()
        return items, total
