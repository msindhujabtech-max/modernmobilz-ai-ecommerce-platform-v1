"""ProductSpecification ORM model.

Normalized key/value specification rows per product (see Phase 1 design
decision: normalized table chosen over JSONB for filterability/comparability).
"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, Index, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.product import Product


class ProductSpecification(Base):
    __tablename__ = "product_specification"
    __table_args__ = (
        Index("ix_product_specification_key_value", "spec_key", "spec_value"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("product.id", ondelete="CASCADE"), nullable=False, index=True
    )

    spec_group: Mapped[str] = mapped_column(String(50), nullable=False)
    spec_key: Mapped[str] = mapped_column(String(100), nullable=False)
    spec_value: Mapped[str] = mapped_column(String(255), nullable=False)
    spec_unit: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    display_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0, server_default="0")

    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), nullable=False
    )

    product: Mapped["Product"] = relationship(back_populates="specifications")

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return f"<ProductSpecification {self.spec_key}={self.spec_value!r}>"
