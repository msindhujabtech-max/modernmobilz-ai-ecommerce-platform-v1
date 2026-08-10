"""Product endpoints (dedicated /products/search added in Step 6)."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories.product_repository import SortField, SortOrder
from app.schemas.common import Page, PaginationMeta
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["products"])


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(db)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate, service: ProductService = Depends(get_product_service)
) -> ProductRead:
    return service.create(payload)


@router.get("", response_model=Page[ProductRead])
def list_products(
    category_id: Optional[int] = Query(default=None),
    brand_id: Optional[int] = Query(default=None),
    price_min: Optional[Decimal] = Query(default=None, ge=0),
    price_max: Optional[Decimal] = Query(default=None, ge=0),
    active: Optional[bool] = Query(default=None),
    sort_by: SortField = Query(default="created_at"),
    sort_order: SortOrder = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ProductService = Depends(get_product_service),
) -> Page[ProductRead]:
    items, total = service.list(
        category_id=category_id,
        brand_id=brand_id,
        price_min=price_min,
        price_max=price_max,
        active=active,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    total_pages = (total + page_size - 1) // page_size if total else 0
    return Page[ProductRead](
        items=items,
        meta=PaginationMeta(total=total, page=page, page_size=page_size, total_pages=total_pages),
    )


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, service: ProductService = Depends(get_product_service)) -> ProductRead:
    return service.get(product_id)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int, payload: ProductUpdate, service: ProductService = Depends(get_product_service)
) -> ProductRead:
    return service.update(product_id, payload)


@router.patch("/{product_id}", response_model=ProductRead)
def patch_product(
    product_id: int, payload: ProductUpdate, service: ProductService = Depends(get_product_service)
) -> ProductRead:
    return service.update(product_id, payload)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def deactivate_product(product_id: int, service: ProductService = Depends(get_product_service)) -> None:
    """Soft delete: sets active=False rather than physically deleting the row."""
    service.deactivate(product_id)
