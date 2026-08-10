"""Product endpoints (implemented in Step 5 & 6)."""
from fastapi import APIRouter

router = APIRouter(prefix="/products", tags=["products"])
