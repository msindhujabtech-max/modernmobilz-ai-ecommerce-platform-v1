"""Declarative base for all ORM models.

Kept in its own module (no model imports here) to avoid circular imports
between models. Alembic's env.py imports `app.db.base_all` instead, which
pulls in every model so `Base.metadata` is complete for autogenerate.
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
