"""initial schema - category, brand, product, product_specification

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-08-10

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Needed for trigram (ILIKE / partial text) search on product.name
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    # --- category -----------------------------------------------------
    op.create_table(
        "category",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("parent_category_id", sa.BigInteger(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["parent_category_id"], ["category.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("name", name="uq_category_name"),
    )
    op.create_index("ix_category_name", "category", ["name"])
    op.create_index("ix_category_parent_category_id", "category", ["parent_category_id"])

    # --- brand ----------------------------------------------------------
    op.create_table(
        "brand",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("logo_url", sa.String(length=500), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("name", name="uq_brand_name"),
    )
    op.create_index("ix_brand_name", "brand", ["name"])

    # --- product ----------------------------------------------------------
    op.create_table(
        "product",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("sku", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("brand_id", sa.BigInteger(), nullable=False),
        sa.Column("category_id", sa.BigInteger(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("discount_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=False, server_default="INR"),
        sa.Column("stock_quantity", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("rating", sa.Numeric(2, 1), nullable=False, server_default="0"),
        sa.Column("review_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["brand_id"], ["brand.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["category_id"], ["category.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("sku", name="uq_product_sku"),
        sa.CheckConstraint("price >= 0", name="ck_product_price_non_negative"),
        sa.CheckConstraint(
            "discount_price IS NULL OR discount_price >= 0", name="ck_product_discount_price_non_negative"
        ),
        sa.CheckConstraint(
            "discount_price IS NULL OR discount_price <= price", name="ck_product_discount_price_lte_price"
        ),
        sa.CheckConstraint("stock_quantity >= 0", name="ck_product_stock_non_negative"),
        sa.CheckConstraint("rating >= 0 AND rating <= 5", name="ck_product_rating_range"),
        sa.CheckConstraint("review_count >= 0", name="ck_product_review_count_non_negative"),
    )
    op.create_index("ix_product_sku", "product", ["sku"], unique=True)
    op.create_index("ix_product_name", "product", ["name"])
    op.create_index("ix_product_brand_id", "product", ["brand_id"])
    op.create_index("ix_product_category_id", "product", ["category_id"])
    op.create_index("ix_product_price", "product", ["price"])
    op.create_index("ix_product_rating", "product", ["rating"])
    op.create_index("ix_product_active", "product", ["active"])
    op.create_index(
        "ix_product_category_active_price", "product", ["category_id", "active", "price"]
    )
    # Trigram index for fast partial/ILIKE search on product name
    op.execute(
        "CREATE INDEX ix_product_name_trgm ON product USING gin (name gin_trgm_ops)"
    )

    # --- product_specification --------------------------------------------
    op.create_table(
        "product_specification",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("spec_group", sa.String(length=50), nullable=False),
        sa.Column("spec_key", sa.String(length=100), nullable=False),
        sa.Column("spec_value", sa.String(length=255), nullable=False),
        sa.Column("spec_unit", sa.String(length=20), nullable=True),
        sa.Column("display_order", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["product_id"], ["product.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_product_specification_product_id", "product_specification", ["product_id"])
    op.create_index(
        "ix_product_specification_key_value", "product_specification", ["spec_key", "spec_value"]
    )


def downgrade() -> None:
    op.drop_table("product_specification")
    op.drop_index("ix_product_name_trgm", table_name="product")
    op.drop_table("product")
    op.drop_table("brand")
    op.drop_table("category")
    op.execute("DROP EXTENSION IF EXISTS pg_trgm")
