"""Order management endpoints."""
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.models.order import Order
from app.core.security import decode_token

router = APIRouter()

class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    total_amount: float
    shipping_address: str
    status: str = "pending"

class OrderResponse(BaseModel):
    id: int
    customer_id: int
    total_amount: float
    status: str
    shipping_address: str
    created_at: datetime
    
    class Config:
        from_attributes = True

def get_current_user_id(token: str) -> int:
    """Extract user ID from token."""
    try:
        payload = decode_token(token)
        return int(payload.get("sub"))
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("", response_model=List[OrderResponse])
def get_orders(token: str, db: Session = Depends(get_db)):
    """Get user's orders."""
    user_id = get_current_user_id(token)
    
    orders = db.query(Order).filter(Order.customer_id == user_id).all()
    return orders

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, token: str, db: Session = Depends(get_db)):
    """Get specific order."""
    user_id = get_current_user_id(token)
    
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == user_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order

@router.post("", response_model=OrderResponse)
def create_order(order_data: OrderCreate, token: str, db: Session = Depends(get_db)):
    """Create a new order."""
    user_id = get_current_user_id(token)
    
    new_order = Order(
        customer_id=user_id,
        total_amount=order_data.total_amount,
        status=order_data.status,
        shipping_address=order_data.shipping_address
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return new_order

@router.put("/{order_id}/cancel")
def cancel_order(order_id: int, token: str, db: Session = Depends(get_db)):
    """Cancel an order."""
    user_id = get_current_user_id(token)
    
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == user_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status == "completed":
        raise HTTPException(status_code=400, detail="Cannot cancel completed order")
    
    order.status = "cancelled"
    db.commit()
    
    return {"message": "Order cancelled", "order": order}

@router.put("/{order_id}/status")
def update_order_status(order_id: int, status: str, token: str, db: Session = Depends(get_db)):
    """Update order status (admin only)."""
    # In production, add admin check
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = status
    db.commit()
    
    return {"message": "Order status updated", "order": order}
