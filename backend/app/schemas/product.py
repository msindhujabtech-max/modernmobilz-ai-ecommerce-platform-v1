"""Product & ProductSpecification Pydantic schemas."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProductSpecificationBase(BaseModel):
    spec_group: str = Field(min_length=1, max_length=50)
    spec_key: str = Field(min_length=1, max_length=100)
    spec_value: str = Field(min_length=1, max_length=255)
    spec_unit: Optional[str] = Field(default=None, max_length=20)
    display_order: int = 0


class ProductSpecificationCreate(ProductSpecificationBase):
    pass


class ProductSpecificationRead(ProductSpecificationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int


class ProductBase(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    brand_id: int
    category_id: int
    price: Decimal = Field(ge=0)
    discount_price: Optional[Decimal] = Field(default=None, ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    stock_quantity: int = Field(default=0, ge=0)
    active: bool = True

    @model_validator(mode="after")
    def _validate_discount_price(self) -> "ProductBase":
        if self.discount_price is not None and self.discount_price > self.price:
            raise ValueError("discount_price must be less than or equal to price")
        return self


class ProductCreate(ProductBase):
    specifications: List[ProductSpecificationCreate] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    sku: Optional[str] = Field(default=None, min_length=1, max_length=64)
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    brand_id: Optional[int] = None
    category_id: Optional[int] = None
    price: Optional[Decimal] = Field(default=None, ge=0)
    discount_price: Optional[Decimal] = Field(default=None, ge=0)
    currency: Optional[str] = Field(default=None, min_length=3, max_length=3)
    stock_quantity: Optional[int] = Field(default=None, ge=0)
    active: Optional[bool] = None
    specifications: Optional[List[ProductSpecificationCreate]] = None
    """If provided, REPLACES all existing specification rows for the product."""


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    description: Optional[str]
    brand_id: int
    category_id: int
    price: Decimal
    discount_price: Optional[Decimal]
    currency: str
    stock_quantity: int
    rating: Decimal
    review_count: int
    active: bool
    created_at: datetime
    updated_at: datetime
    specifications: List[ProductSpecificationRead] = Field(default_factory=list)
