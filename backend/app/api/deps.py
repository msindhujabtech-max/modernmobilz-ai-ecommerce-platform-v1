"""Common FastAPI dependencies shared across endpoint modules."""
from __future__ import annotations

from app.db.session import get_db  # re-exported for convenient single import point
from app.schemas.common import PaginationParams

__all__ = ["get_db", "PaginationParams"]
