"""Checkout and payment endpoints."""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db.session import get_db
from app.models.order import Order
from app.models.payment import Payment
from app.models.cart import Cart
from app.core.security import decode_token

router = APIRouter()

class CheckoutRequest(BaseModel):
    shipping_address: str
    shipping_city: str
    shipping_postal_code: str
    payment_method: str  # "credit_card", "debit_card", "upi", "net_banking"

class PaymentRequest(BaseModel):
    order_id: int
    payment_method: str
    amount: float
    card_number: str = None
    expiry: str = None
    cvv: str = None

class CheckoutResponse(BaseModel):
    order_id: int
    total_amount: float
    status: str
    message: str

class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    amount: float
    status: str
    payment_method: str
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

@router.post("/initiate", response_model=CheckoutResponse)
def initiate_checkout(checkout_data: CheckoutRequest, token: str, db: Session = Depends(get_db)):
    """Initiate checkout from cart."""
    user_id = get_current_user_id(token)
    
    # Get user's cart
    cart = db.query(Cart).filter(Cart.customer_id == user_id).first()
    if not cart or cart.total_amount == 0:
        raise HTTPException(status_code=400, detail="Cart is empty")
    
    # Create order
    new_order = Order(
        customer_id=user_id,
        total_amount=cart.total_amount,
        status="pending",
        shipping_address=f"{checkout_data.shipping_address}, {checkout_data.shipping_city}, {checkout_data.shipping_postal_code}"
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return {
        "order_id": new_order.id,
        "total_amount": new_order.total_amount,
        "status": "pending",
        "message": "Order created. Proceed to payment."
    }

@router.post("/process-payment", response_model=PaymentResponse)
def process_payment(payment_data: PaymentRequest, token: str, db: Session = Depends(get_db)):
    """Process payment for order."""
    user_id = get_current_user_id(token)
    
    # Verify order belongs to user
    order = db.query(Order).filter(
        Order.id == payment_data.order_id,
        Order.customer_id == user_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Validate payment amount
    if payment_data.amount != order.total_amount:
        raise HTTPException(status_code=400, detail="Payment amount mismatch")
    
    # In production, integrate with payment gateway (Stripe, Razorpay, etc.)
    # For now, simulate successful payment
    
    payment = Payment(
        order_id=payment_data.order_id,
        amount=payment_data.amount,
        payment_method=payment_data.payment_method,
        status="success",  # In production, set based on gateway response
        transaction_id=f"TXN_{order.id}_{datetime.now().timestamp()}"
    )
    
    db.add(payment)
    
    # Update order status
    order.status = "confirmed"
    
    # Clear cart
    cart = db.query(Cart).filter(Cart.customer_id == user_id).first()
    if cart:
        cart.total_amount = 0
    
    db.commit()
    db.refresh(payment)
    
    return payment

@router.get("/order-status/{order_id}")
def get_order_status(order_id: int, token: str, db: Session = Depends(get_db)):
    """Get order and payment status."""
    user_id = get_current_user_id(token)
    
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.customer_id == user_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    payment = db.query(Payment).filter(Payment.order_id == order_id).first()
    
    return {
        "order_id": order.id,
        "order_status": order.status,
        "total_amount": order.total_amount,
        "payment_status": payment.status if payment else "pending",
        "created_at": order.created_at
    }
