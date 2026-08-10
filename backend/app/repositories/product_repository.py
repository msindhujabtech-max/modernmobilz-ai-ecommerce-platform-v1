"""Product repository — filtering, sorting, and SKU lookup."""
from __future__ import annotations

from decimal import Decimal
from typing import List, Literal, Optional, Tuple

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.product import Product
from app.repositories.base import BaseRepository

SortField = Literal["price", "rating", "created_at", "name"]
SortOrder = Literal["asc", "desc"]

_SORT_COLUMNS = {
    "price": Product.price,
    "rating": Product.rating,
    "created_at": Product.created_at,
    "name": Product.name,
}


class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Product)

    def get(self, id_: int) -> Optional[Product]:
        stmt = (
            select(Product)
            .options(selectinload(Product.specifications))
            .where(Product.id == id_)
        )
        return self.db.execute(stmt).scalars().first()

    def get_by_sku(self, sku: str) -> Optional[Product]:
        stmt = select(Product).where(func.lower(Product.sku) == sku.lower())
        return self.db.execute(stmt).scalars().first()

    def list_filtered(
        self,
        *,
        category_id: Optional[int] = None,
        brand_id: Optional[int] = None,
        price_min: Optional[Decimal] = None,
        price_max: Optional[Decimal] = None,
        rating_min: Optional[Decimal] = None,
        active: Optional[bool] = None,
        name_query: Optional[str] = None,
        sku_query: Optional[str] = None,
        keyword: Optional[str] = None,
        in_stock: Optional[bool] = None,
        sort_by: SortField = "created_at",
        sort_order: SortOrder = "desc",
        offset: int = 0,
        limit: int = 20,
    ) -> Tuple[List[Product], int]:
        stmt = select(Product).options(selectinload(Product.specifications))
        count_stmt = select(func.count()).select_from(Product)

        conditions = []
        if category_id is not None:
            conditions.append(Product.category_id == category_id)
        if brand_id is not None:
            conditions.append(Product.brand_id == brand_id)
        if price_min is not None:
            conditions.append(Product.price >= price_min)
        if price_max is not None:
            conditions.append(Product.price <= price_max)
        if rating_min is not None:
            conditions.append(Product.rating >= rating_min)
        if active is not None:
            conditions.append(Product.active == active)
        if name_query:
            conditions.append(Product.name.ilike(f"%{name_query}%"))
        if sku_query:
            conditions.append(Product.sku.ilike(f"%{sku_query}%"))
        if keyword:
            # Used by /products/search: matches name OR sku (Section 8).
            conditions.append(
                or_(Product.name.ilike(f"%{keyword}%"), Product.sku.ilike(f"%{keyword}%"))
            )
        if in_stock is True:
            conditions.append(Product.stock_quantity > 0)
        elif in_stock is False:
            conditions.append(Product.stock_quantity == 0)

        for cond in conditions:
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)

        order_col = _SORT_COLUMNS.get(sort_by, Product.created_at)
        stmt = stmt.order_by(asc(order_col) if sort_order == "asc" else desc(order_col))
        stmt = stmt.offset(offset).limit(limit)

        items = list(self.db.execute(stmt).scalars().unique().all())
        total = self.db.execute(count_stmt).scalar_one()
        return items, total
