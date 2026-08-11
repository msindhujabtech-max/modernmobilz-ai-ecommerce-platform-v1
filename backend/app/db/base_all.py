"""Import every ORM model so `Base.metadata` is fully populated.

Only used by Alembic (env.py) and anywhere metadata-based schema
creation/introspection is needed. Application code should import models
directly from `app.models`.
"""
from app.db.base import Base  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.brand import Brand  # noqa: F401
from app.models.product import Product  # noqa: F401
from app.models.product_specification import ProductSpecification  # noqa: F401
from app.models.customer import Customer  # noqa: F401
from app.models.cart import Cart, CartItem  # noqa: F401
from app.models.wishlist import Wishlist, WishlistItem  # noqa: F401
from app.models.order import Order, OrderItem  # noqa: F401
from app.models.payment import Payment  # noqa: F401
