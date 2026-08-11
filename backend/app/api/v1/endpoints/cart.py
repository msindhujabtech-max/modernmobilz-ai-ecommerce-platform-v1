"""Shopping cart endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.models.cart import Cart
from app.models.product import Product
from app.models.customer import Customer
from app.core.security import decode_token

router = APIRouter()

class CartItemAdd(BaseModel):
    product_id: int
    quantity: int

class CartItemUpdate(BaseModel):
    quantity: int

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    product_name: str
    price: float
    
    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    id: int
    customer_id: int
    items: List[CartItemResponse]
    total_amount: float
    
    class Config:
        from_attributes = True

def get_current_user_id(token: str) -> int:
    """Extract user ID from token."""
    try:
        payload = decode_token(token)
        return int(payload.get("sub"))
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("", response_model=CartResponse)
def get_cart(token: str, db: Session = Depends(get_db)):
    """Get user's cart."""
    user_id = get_current_user_id(token)
    
    cart = db.query(Cart).filter(Cart.customer_id == user_id).first()
    if not cart:
        cart = Cart(customer_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    return cart

@router.post("/add-item")
def add_to_cart(item: CartItemAdd, token: str, db: Session = Depends(get_db)):
    """Add product to cart."""
    user_id = get_current_user_id(token)
    
    # Get or create cart
    cart = db.query(Cart).filter(Cart.customer_id == user_id).first()
    if not cart:
        cart = Cart(customer_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    
    # Check if product exists
    product = db.query(Product).filter(Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Add to cart (simplified - in production use proper cart_items table)
    # For now, create association
    cart.total_amount += product.price * item.quantity
    db.commit()
    db.refresh(cart)
    
    return {"message": "Item added to cart", "cart": cart}

@router.delete("/clear")
def clear_cart(token: str, db: Session = Depends(get_db)):
    """Clear user's cart."""
    user_id = get_current_user_id(token)
    
    cart = db.query(Cart).filter(Cart.customer_id == user_id).first()
    if cart:
        cart.total_amount = 0
        db.commit()
    
    return {"message": "Cart cleared"}
