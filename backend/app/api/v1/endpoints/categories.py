"""Category endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.schemas.common import Page, PaginationMeta
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["categories"])


def get_category_service(db: Session = Depends(get_db)) -> CategoryService:
    return CategoryService(db)


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate, service: CategoryService = Depends(get_category_service)
) -> CategoryRead:
    return service.create(payload)


@router.get("", response_model=Page[CategoryRead])
def list_categories(
    parent_category_id: Optional[int] = Query(default=None),
    active: Optional[bool] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: CategoryService = Depends(get_category_service),
) -> Page[CategoryRead]:
    items, total = service.list(
        parent_category_id=parent_category_id, active=active, page=page, page_size=page_size
    )
    total_pages = (total + page_size - 1) // page_size if total else 0
    return Page[CategoryRead](
        items=items,
        meta=PaginationMeta(total=total, page=page, page_size=page_size, total_pages=total_pages),
    )


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(
    category_id: int, service: CategoryService = Depends(get_category_service)
) -> CategoryRead:
    return service.get(category_id)


@router.put("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    payload: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
) -> CategoryRead:
    return service.update(category_id, payload)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def deactivate_category(
    category_id: int, service: CategoryService = Depends(get_category_service)
) -> None:
    """Soft delete: sets active=False rather than physically deleting the row."""
    service.deactivate(category_id)
