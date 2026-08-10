"""ModernMobilz FastAPI application entrypoint."""
from fastapi import FastAPI

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.error_handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestLoggingMiddleware

configure_logging(settings.LOG_LEVEL)

app = FastAPI(
    title=settings.APP_NAME,
    description="ModernMobilz — Mobile & Consumer Electronics E-Commerce Platform API",
    version="0.1.0",
)

app.add_middleware(RequestLoggingMiddleware)
register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["health"])
def health_check() -> dict:
    """Simple liveness check."""
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}
