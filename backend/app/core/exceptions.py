"""Application-level exceptions.

Services/repositories raise these; a single set of FastAPI exception
handlers (see core/error_handlers.py) converts them into the standard
API error envelope:

    {"success": false, "error": {"code": "...", "message": "..."}}
"""
from __future__ import annotations


class AppException(Exception):
    """Base class for all handled application exceptions."""

    status_code: int = 400
    code: str = "APP_ERROR"

    def __init__(self, message: str, *, code: str | None = None, status_code: int | None = None) -> None:
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code
        super().__init__(message)


class NotFoundException(AppException):
    status_code = 404
    code = "NOT_FOUND"


class ConflictException(AppException):
    """Use for uniqueness violations (e.g. duplicate SKU/brand/category name)."""

    status_code = 409
    code = "CONFLICT"


class ValidationException(AppException):
    """Use for business-rule validation failures not caught by Pydantic."""

    status_code = 422
    code = "VALIDATION_ERROR"
