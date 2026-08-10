"""Aggregates all v1 endpoint routers into a single APIRouter."""
from fastapi import APIRouter

from app.api.v1.endpoints import brands, categories, products

api_router = APIRouter()
api_router.include_router(categories.router)
api_router.include_router(brands.router)
api_router.include_router(products.router)
