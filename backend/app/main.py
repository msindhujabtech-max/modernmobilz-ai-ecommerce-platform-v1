"""ModernMobilz FastAPI application entrypoint."""
from fastapi import FastAPI

from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="ModernMobilz — Mobile & Consumer Electronics E-Commerce Platform API",
    version="0.1.0",
)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    """Simple liveness check."""
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}
