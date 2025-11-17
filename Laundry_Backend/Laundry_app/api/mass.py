from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
import random
import string
from datetime import datetime

from db.session import get_db
from models.order import Order, OrderStatus
from models.order_item import OrderItem
from schemas.order import OrderCreate, OrderUpdate, OrderResponse, OrderItemCreate
from dependencies.auth import get_current_staff_user
from models.user import User

router = APIRouter()

def generate_order_number():
    """Generate unique order number"""
    date_str = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD{date_str}-{random_str}"

def generate_token():
    """Generate unique token like TK101"""
    return f"TK{random.randint(100, 999)}"

# ✅ GET /api/v1/staff/orders - Get all orders with filters
@router.get("/", response_model=List[OrderResponse])
def get_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[OrderStatus] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Get all orders with search and status filters"""
    statement = select(Order)
    
    # Status filter
    if status:
        statement = statement.where(Order.status == status)
    
    # Search filter (by name, mobile, order number, token)
    if search:
        search = f"%{search}%"
        statement = statement.where(
            (Order.user.has(User.name.ilike(search))) |
            (Order.user.has(User.mobile_no.ilike(search))) |
            (Order.Token_no.ilike(search))
        )
    
    statement = statement.offset(skip).limit(limit).order_by(Order.created_at.desc())
    orders = db.exec(statement).all()
    
    # Enhance response with user details
    enhanced_orders = []
    for order in orders:
        order_data = {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "address_id": order.address_id,
            "Token_no": order.Token_no,
            "service": order.service,
            "status": order.status,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "user_name": order.user.name if order.user else None,
            "user_mobile": order.user.mobile_no if order.user else None,
            "items": [
                {
                    "order_item_id": item.order_item_id,
                    "product_name": item.product_name,
                    "quantity": item.quantity,
                    "service": item.service
                }
                for item in order.items
            ]
        }
        enhanced_orders.append(order_data)
    
    return enhanced_orders

# ✅ POST /api/v1/staff/orders - Create a new order
@router.post("/", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Create a new order (Staff can create orders for any customer)"""
    # Generate order number and token
    token_no = generate_token()
    
    # Create order
    db_order = Order(
        user_id=order_data.user_id,
        address_id=order_data.address_id,
        Token_no=token_no,
        service=order_data.service,
        status=OrderStatus.PENDING,
        created_by=current_user.email,
        updated_by=current_user.email
    )
    
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    # Create order items
    if order_data.items:
        for item_data in order_data.items:
            db_item = OrderItem(
                order_id=db_order.order_id,
                category_name=item_data.category_name,
                product_name=item_data.product_name,
                quantity=item_data.quantity,
                service=order_data.service
            )
            db.add(db_item)
        
        db.commit()
        db.refresh(db_order)
    
    # Enhance response
    order_response = {
        "order_id": db_order.order_id,
        "user_id": db_order.user_id,
        "address_id": db_order.address_id,
        "Token_no": db_order.Token_no,
        "service": db_order.service,
        "status": db_order.status,
        "created_at": db_order.created_at,
        "updated_at": db_order.updated_at,
        "user_name": db_order.user.name if db_order.user else None,
        "user_mobile": db_order.user.mobile_no if db_order.user else None,
        "items": [
            {
                "order_item_id": item.order_item_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "service": item.service
            }
            for item in db_order.items
        ]
    }
    
    return order_response

# ✅ GET /api/v1/staff/orders/{order_id} - Get single order
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Get specific order by ID"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Enhance response
    order_response = {
        "order_id": order.order_id,
        "user_id": order.user_id,
        "address_id": order.address_id,
        "Token_no": order.Token_no,
        "service": order.service,
        "status": order.status,
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "user_name": order.user.name if order.user else None,
        "user_mobile": order.user.mobile_no if order.user else None,
        "items": [
            {
                "order_item_id": item.order_item_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "service": item.service
            }
            for item in order.items
        ]
    }
    
    return order_response

#  PUT /api/v1/staff/orders/{order_id} - Update order
@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Update order status and details - Staff manually enters Token_no"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    update_data = order_update.dict(exclude_unset=True)
    
    # Auto-set picked_at when status changes to PICKED
    if 'status' in update_data and update_data['status'] == OrderStatus.PICKED:
        order.picked_at = datetime.utcnow()
        #  Staff must manually provide Token_no when picking order
        if not order.Token_no and 'Token_no' not in update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token_no is required when status is changed to 'picked'"
            )
    
    #  Validate Token_no format if provided
    if 'Token_no' in update_data:
        token_no = update_data['Token_no']
        if not token_no.startswith('TK'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token_no must start with 'TK' (e.g., TK101)"
            )
        if len(token_no) < 3:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token_no must be at least 3 characters (e.g., TK101)"
            )
    
    # Update fields
    for key, value in update_data.items():
        setattr(order, key, value)
    
    order.updated_at = datetime.utcnow()
    order.updated_by = current_user.email
    
    db.add(order)
    db.commit()
    db.refresh(order)
    
    # Enhance response
    order_response = {
        "order_id": order.order_id,
        "user_id": order.user_id,
        "address_id": order.address_id,
        "Token_no": order.Token_no,
        "service": order.service,
        "status": order.status,
        "created_at": order.created_at,
        "updated_at": order.updated_at,
        "user_name": order.user.name if order.user else None,
        "user_mobile": order.user.mobile_no if order.user else None,
        "items": [
            {
                "order_item_id": item.order_item_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "service": item.service
            }
            for item in order.items
        ]
    }
    
    return order_response

#  DELETE /api/v1/staff/orders/{order_id} - Delete order
@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Delete order and its items"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Delete associated order items first
    items_statement = select(OrderItem).where(OrderItem.order_id == order_id)
    order_items = db.exec(items_statement).all()
    for item in order_items:
        db.delete(item)
    
    # Delete order
    db.delete(order)
    db.commit()
    
    return {"message": "Order deleted successfully"}

# Quick action endpoints
@router.post("/{order_id}/confirm")
def confirm_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick confirm order"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = OrderStatus.CONFIRMED
    order.updated_at = datetime.utcnow()
    order.updated_by = current_user.email
    
    db.add(order)
    db.commit()
    
    return {"message": "Order confirmed successfully"}

@router.post("/{order_id}/pick")
def pick_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick pick order with auto token generation"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = OrderStatus.PICKED
    order.picked_at = datetime.utcnow()
    if not order.Token_no:
        order.Token_no = generate_token()
    order.updated_at = datetime.utcnow()
    order.updated_by = current_user.email
    
    db.add(order)
    db.commit()
    
    return {
        "message": "Order picked successfully", 
        "Token_no": order.Token_no
    }

@router.post("/{order_id}/complete")
def complete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick complete order"""
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = OrderStatus.COMPLETED
    order.updated_at = datetime.utcnow()
    order.updated_by = current_user.email
    
    db.add(order)
    db.commit()
    
    return {"message": "Order completed successfully"}