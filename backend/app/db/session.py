"""SQLAlchemy engine/session setup and FastAPI DB dependency."""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# Create engine with SQLite-specific settings if using SQLite
engine_kwargs = {"pool_pre_ping": True, "future": True}
if settings.USE_SQLITE:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
    engine_kwargs["echo"] = False

engine = create_engine(settings.DATABASE_URL, **engine_kwargs)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a DB session and always closes it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
