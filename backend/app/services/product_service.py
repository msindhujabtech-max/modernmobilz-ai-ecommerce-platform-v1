"""Product service — business logic + validation (Section 10)."""
from __future__ import annotations

from decimal import Decimal
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException, ValidationException
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import Product
from app.models.product_specification import ProductSpecification
from app.repositories.product_repository import ProductRepository, SortField, SortOrder
from app.schemas.product import ProductCreate, ProductSpecificationCreate, ProductUpdate


class ProductService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ProductRepository(db)

    # --- reads -----------------------------------------------------------
    def get(self, product_id: int) -> Product:
        product = self.repo.get(product_id)
        if product is None:
            raise NotFoundException(f"Product {product_id} was not found", code="PRODUCT_NOT_FOUND")
        return product

    def list(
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
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Product], int]:
        offset = (page - 1) * page_size
        return self.repo.list_filtered(
            category_id=category_id,
            brand_id=brand_id,
            price_min=price_min,
            price_max=price_max,
            rating_min=rating_min,
            active=active,
            name_query=name_query,
            sku_query=sku_query,
            keyword=keyword,
            in_stock=in_stock,
            sort_by=sort_by,
            sort_order=sort_order,
            offset=offset,
            limit=page_size,
        )

    def search(
        self,
        *,
        q: Optional[str] = None,
        category_id: Optional[int] = None,
        brand_id: Optional[int] = None,
        price_min: Optional[Decimal] = None,
        price_max: Optional[Decimal] = None,
        rating_min: Optional[Decimal] = None,
        in_stock: Optional[bool] = None,
        active: Optional[bool] = True,
        sort_by: SortField = "created_at",
        sort_order: SortOrder = "desc",
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Product], int]:
        """Database-backed search (Section 8): keyword (name/SKU) + structured
        filters. Defaults to active=True since search is a customer-facing
        feature. Will be enhanced with semantic/vector search in a later phase."""
        return self.list(
            category_id=category_id,
            brand_id=brand_id,
            price_min=price_min,
            price_max=price_max,
            rating_min=rating_min,
            active=active,
            keyword=q,
            in_stock=in_stock,
            sort_by=sort_by,
            sort_order=sort_order,
            page=page,
            page_size=page_size,
        )

    # --- writes ------------------------------------------------------------
    def create(self, data: ProductCreate) -> Product:
        self._validate_unique_sku(data.sku)
        self._validate_brand_exists(data.brand_id)
        self._validate_category_exists(data.category_id)

        product = Product(
            sku=data.sku,
            name=data.name,
            description=data.description,
            brand_id=data.brand_id,
            category_id=data.category_id,
            price=data.price,
            discount_price=data.discount_price,
            currency=data.currency,
            stock_quantity=data.stock_quantity,
            active=data.active,
        )
        product.specifications = [self._build_spec(s) for s in data.specifications]
        return self.repo.create(product)

    def update(self, product_id: int, data: ProductUpdate) -> Product:
        product = self.get(product_id)

        if data.sku is not None and data.sku.lower() != product.sku.lower():
            self._validate_unique_sku(data.sku)
            product.sku = data.sku
        if data.brand_id is not None:
            self._validate_brand_exists(data.brand_id)
            product.brand_id = data.brand_id
        if data.category_id is not None:
            self._validate_category_exists(data.category_id)
            product.category_id = data.category_id

        if data.name is not None:
            product.name = data.name
        if data.description is not None:
            product.description = data.description
        if data.currency is not None:
            product.currency = data.currency
        if data.stock_quantity is not None:
            product.stock_quantity = data.stock_quantity
        if data.active is not None:
            product.active = data.active

        new_price = data.price if data.price is not None else product.price
        new_discount = (
            data.discount_price if data.discount_price is not None else product.discount_price
        )
        if new_discount is not None and new_discount > new_price:
            raise ValidationException(
                "discount_price must be less than or equal to price", code="INVALID_DISCOUNT_PRICE"
            )
        if data.price is not None:
            product.price = data.price
        if data.discount_price is not None:
            product.discount_price = data.discount_price

        if data.specifications is not None:
            product.specifications.clear()
            product.specifications = [self._build_spec(s) for s in data.specifications]

        return self.repo.update(product)

    def deactivate(self, product_id: int) -> Product:
        """Soft delete: prefer deactivation over physically deleting business data (Section 5)."""
        product = self.get(product_id)
        product.active = False
        return self.repo.update(product)

    # --- validation helpers --------------------------------------------------
    def _validate_unique_sku(self, sku: str) -> None:
        existing = self.repo.get_by_sku(sku)
        if existing is not None:
            raise ConflictException(f"Product with SKU '{sku}' already exists", code="PRODUCT_SKU_EXISTS")

    def _validate_brand_exists(self, brand_id: int) -> None:
        if self.db.get(Brand, brand_id) is None:
            raise ValidationException(f"Brand {brand_id} does not exist", code="INVALID_BRAND")

    def _validate_category_exists(self, category_id: int) -> None:
        if self.db.get(Category, category_id) is None:
            raise ValidationException(f"Category {category_id} does not exist", code="INVALID_CATEGORY")

    @staticmethod
    def _build_spec(spec: ProductSpecificationCreate) -> ProductSpecification:
        return ProductSpecification(
            spec_group=spec.spec_group,
            spec_key=spec.spec_key,
            spec_value=spec.spec_value,
            spec_unit=spec.spec_unit,
            display_order=spec.display_order,
        )
