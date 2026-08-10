"""Brand endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.brand import BrandCreate, BrandRead, BrandUpdate
from app.schemas.common import Page, PaginationMeta
from app.services.brand_service import BrandService

router = APIRouter(prefix="/brands", tags=["brands"])


def get_brand_service(db: Session = Depends(get_db)) -> BrandService:
    return BrandService(db)


@router.post("", response_model=BrandRead, status_code=status.HTTP_201_CREATED)
def create_brand(payload: BrandCreate, service: BrandService = Depends(get_brand_service)) -> BrandRead:
    return service.create(payload)


@router.get("", response_model=Page[BrandRead])
def list_brands(
    active: Optional[bool] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: BrandService = Depends(get_brand_service),
) -> Page[BrandRead]:
    items, total = service.list(active=active, page=page, page_size=page_size)
    total_pages = (total + page_size - 1) // page_size if total else 0
    return Page[BrandRead](
        items=items,
        meta=PaginationMeta(total=total, page=page, page_size=page_size, total_pages=total_pages),
    )


@router.get("/{brand_id}", response_model=BrandRead)
def get_brand(brand_id: int, service: BrandService = Depends(get_brand_service)) -> BrandRead:
    return service.get(brand_id)


@router.put("/{brand_id}", response_model=BrandRead)
def update_brand(
    brand_id: int, payload: BrandUpdate, service: BrandService = Depends(get_brand_service)
) -> BrandRead:
    return service.update(brand_id, payload)


@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def deactivate_brand(brand_id: int, service: BrandService = Depends(get_brand_service)) -> None:
    """Soft delete: sets active=False rather than physically deleting the row."""
    service.deactivate(brand_id)
