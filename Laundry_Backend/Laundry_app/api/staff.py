from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session, select
from typing import List, Optional
import random
import string
from datetime import datetime

from db.session import get_db
from models.order import Order, OrderStatus
from models.order_item import OrderItem
from schemas.order import OrderCreate, OrderUpdate, OrderResponse, OrderItemCreate, StaffOrderCreate
from dependencies.auth import get_current_staff_user
from models.user import User
from sqlalchemy.orm import selectinload
from models.address import Address

router = APIRouter()

def generate_order_number():
    """Generate unique order number"""
    date_str = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD{date_str}-{random_str}"

def generate_token():
    """Generate unique token like TK101"""
    return f"TK{random.randint(100, 999)}"







# ----------------------------------------------------------------------

# -----------------------------------------------------------------------






@router.post("/", response_model=OrderResponse)
def create_order(
    order_data: StaffOrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Create a new order (Staff can create orders for any customer)"""
    try:
        print(f" NEW FILE - Staff creating order. Staff ID: {current_user.user_id}")
        
        # Generate order number and token
        token_no = generate_token()
        
        # FIX: USE EXISTING CUSTOMER ONLY - NO NEW CUSTOMER CREATION
        # Use user ID 99 (python user)
        customer = db.get(User, 99)
        
        if not customer:
            # If user 99 doesn't exist, use current staff
            customer = current_user
        
        print(f" Using customer: {customer.name} (ID: {customer.user_id})")
        
        # Create address for the customer
        from models.address import Address
        customer_address = Address(
            user_id=customer.user_id,
            name=customer.name,
            mobile_no=customer.mobile_no,
            address_line1=order_data.address_line1,
            address_line2=order_data.address_line2,
            city=order_data.city,
            state=order_data.state,
            pincode=order_data.pincode,
            # landmark=order_data.landmark
        )
        db.add(customer_address)
        db.commit()
        db.refresh(customer_address)
        print(f" Created address: {customer_address.address_id}")
        
        # Create order
        db_order = Order(
            user_id=customer.user_id,
            address_id=customer_address.address_id,
            Token_no=token_no,
            service=order_data.service,
            status=OrderStatus.PENDING,
            created_by=current_user.email,
            updated_by=current_user.email
        )
        
        db.add(db_order)
        db.commit()
        db.refresh(db_order)
        
        print(f"Order created: {db_order.Token_no}")
        
        # Create order items
        created_items = []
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
                created_items.append(db_item)
            
            db.commit()
            
            for item in created_items:
                db.refresh(item)
        
        # Get user details
        user = db.get(User, db_order.user_id)
        address = db.get(Address, db_order.address_id)
        
        # Get order items - FIXED: db.execute() instead of db.exec()
        order_items = db.execute(
            select(OrderItem).where(OrderItem.order_id == db_order.order_id)
        ).scalars().all()
        
        # Build items response
        items_response = []
        for item in order_items:
            items_response.append({
                "order_item_id": item.order_item_id,
                "order_id": item.order_id,
                "category_name": item.category_name,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "service": item.service,
                "status": item.status,
                "created_at": item.created_at,
                "updated_at": item.updated_at,
                "created_by": item.created_by,
                "updated_by": item.updated_by
            })
        
        # Build address details
        address_details = None
        if address:
            address_details = {
                "address_line1": address.address_line1,
                "address_line2": address.address_line2,
                "city": address.city,
                "state": address.state,
                "pincode": address.pincode,
                # "landmark": address.landmark
            }
        
        # Build complete response
        response_data = {
            "order_id": db_order.order_id,
            "user_id": db_order.user_id,
            "address_id": db_order.address_id,
            "Token_no": db_order.Token_no,
            "service": db_order.service,
            "status": db_order.status,
            "created_at": db_order.created_at,
            "updated_at": db_order.updated_at,
            "created_by": db_order.created_by,
            "updated_by": db_order.updated_by,
            # Address fields
            "address_line1": order_data.address_line1,
            "address_line2": order_data.address_line2,
            "city": order_data.city,
            "state": order_data.state,
            "pincode": order_data.pincode,
            # "landmark": order_data.landmark,
            # User details
            "user_name": user.name if user else None,
            "user_mobile": user.mobile_no if user else None,
            # Relationships
            "address_details": address_details,
            "items": items_response,
            "order_items": items_response
        }
        
        return OrderResponse(**response_data)
        
    except Exception as e:
        db.rollback()
        print(f" Staff order creation error: {str(e)}")
        import traceback
        print(f" Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Staff order creation failed: {str(e)}")

# ✅ FIX: GET ORDER WITHOUT RELATIONSHIP ISSUES
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Get specific order by ID"""
    try:
        print(f"Getting order: {order_id}")
        
        # Get order
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # ✅ FIX: MANUALLY LOAD RELATIONSHIPS
        # Get related data manually
        user = db.get(User, order.user_id)
        address = db.get(Address, order.address_id)
        
        # Get order items - FIXED: db.execute() instead of db.exec()
        order_items = db.execute(
            select(OrderItem).where(OrderItem.order_id == order_id)
        ).scalars().all()
        
        # Build items response
        items_response = []
        for item in order_items:
            items_response.append({
                "order_item_id": item.order_item_id,
                "order_id": item.order_id,
                "category_name": item.category_name,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "service": item.service,
                "status": item.status,
                "created_at": item.created_at,
                "updated_at": item.updated_at,
                "created_by": item.created_by,
                "updated_by": item.updated_by
            })
        
        # Build address details
        address_details = None
        if address:
            address_details = {
                "address_line1": address.address_line1,
                "address_line2": address.address_line2,
                "city": address.city,
                "state": address.state,
                "pincode": address.pincode,
                # "landmark": address.landmark
            }
        
        # Build complete response
        response_data = {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "address_id": order.address_id,
            "Token_no": order.Token_no,
            "service": order.service,
            "status": order.status,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "created_by": order.created_by,
            "updated_by": order.updated_by,
            # Address fields (use from address if available)
            "address_line1": address.address_line1 if address else "",
            "address_line2": address.address_line2 if address else "",
            "city": address.city if address else "",
            "state": address.state if address else "",
            "pincode": address.pincode if address else "",
            # "landmark": address.landmark if address else "",
            # User details
            "user_name": user.name if user else None,
            "user_mobile": user.mobile_no if user else None,
            # Relationships
            "address_details": address_details,
            "items": items_response,
            "order_items": items_response
        }
        
        return OrderResponse(**response_data)
        
    except Exception as e:
        print(f"Get order error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get order: {str(e)}")

# ✅ FIX: GET ORDERS LIST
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
    try:
        print(f"Staff getting orders. Staff ID: {current_user.user_id}")
        
        statement = select(Order)
        
        # Status filter
        if status:
            statement = statement.where(Order.status == status)
        
        # Search filter
        if search:
            search = f"%{search}%"
            statement = statement.where(
                (Order.Token_no.ilike(search))
            )
        
        statement = statement.offset(skip).limit(limit).order_by(Order.created_at.desc())
        
        # FIXED: db.execute() instead of db.exec()
        orders = db.execute(statement).scalars().all()
        
        # ✅ FIX: MANUALLY BUILD RESPONSES FOR LIST
        orders_response = []
        for order in orders:
            # Get related data for each order
            user = db.get(User, order.user_id)
            address = db.get(Address, order.address_id)
            
            # Get order items - FIXED: db.execute() instead of db.exec()
            order_items = db.execute(
                select(OrderItem).where(OrderItem.order_id == order.order_id)
            ).scalars().all()
            
            # Build items response
            items_response = []
            for item in order_items:
                items_response.append({
                    "order_item_id": item.order_item_id,
                    "order_id": item.order_id,
                    "category_name": item.category_name,
                    "product_name": item.product_name,
                    "quantity": item.quantity,
                    "service": item.service,
                    "status": item.status,
                    "created_at": item.created_at,
                    "updated_at": item.updated_at
                })
            
            # Build address details
            address_details = None
            if address:
                address_details = {
                    "address_line1": address.address_line1,
                    "address_line2": address.address_line2,
                    "city": address.city,
                    "state": address.state,
                    "pincode": address.pincode
                }
            
            # Build order response
            order_response = OrderResponse(
                order_id=order.order_id,
                user_id=order.user_id,
                address_id=order.address_id,
                Token_no=order.Token_no,
                service=order.service,
                status=order.status,
                created_at=order.created_at,
                updated_at=order.updated_at,
                created_by=order.created_by,
                updated_by=order.updated_by,
                address_line1=address.address_line1 if address else "",
                address_line2=address.address_line2 if address else "",
                city=address.city if address else "",
                state=address.state if address else "",
                pincode=address.pincode if address else "",
                # landmark=address.landmark if address else "",
                user_name=user.name if user else None,
                user_mobile=user.mobile_no if user else None,
                address_details=address_details,
                items=items_response,
                order_items=items_response
            )
            
            orders_response.append(order_response)
        
        return orders_response
        
    except Exception as e:
        print(f"Get orders error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get orders: {str(e)}")

# PUT /api/v1/staff/orders/{order_id} - Update order
@router.put("/{order_id}", response_model=OrderResponse)
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Update order status and details"""
    try:
        print(f" Updating order: {order_id}")
        
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Update fields
        update_data = order_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(order, key, value)
        
        order.updated_at = datetime.utcnow()
        order.updated_by = current_user.email
        
        db.add(order)
        db.commit()
        db.refresh(order)
        
        print(f" Order updated: {order.Token_no}")
        return order
        
    except Exception as e:
        db.rollback()
        print(f" Update order error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update order: {str(e)}")

# DELETE /api/v1/staff/orders/{order_id} - Delete order
@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Delete order and its items"""
    try:
        print(f" Deleting order: {order_id}")
        
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Delete associated order items first - FIXED: db.execute() instead of db.exec()
        items_statement = select(OrderItem).where(OrderItem.order_id == order_id)
        order_items = db.execute(items_statement).scalars().all()
        for item in order_items:
            db.delete(item)
        
        # Delete order
        db.delete(order)
        db.commit()
        
        print(f" Order deleted: {order_id}")
        return {"message": "Order deleted successfully"}
        
    except Exception as e:
        db.rollback()
        print(f" Delete order error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete order: {str(e)}")

# Quick action endpoints

@router.post("/{order_id}/confirm")
def confirm_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick confirm order"""
    try:
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        order.status = OrderStatus.CONFIRMED
        order.updated_at = datetime.utcnow()
        order.updated_by = current_user.email
        
        db.add(order)
        db.commit()
        
        return {"message": "Order confirmed successfully", "Token_no": order.Token_no}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to confirm order: {str(e)}")

@router.post("/{order_id}/pick")
def pick_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick pick order with auto token generation"""
    try:
        print(f" Picking order: {order_id}")
        
        # Get order with relationship
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        print(f" Order found - ID: {order.order_id}, Token: {order.Token_no}, Status: {order.status}")
        
        # Update order status to PICKED
        order.status = OrderStatus.PICKED
        
        # Generate token if not exists
        if not order.Token_no:
            new_token = generate_token()
            order.Token_no = new_token
            print(f" Generated new token: {new_token}")
        else:
            print(f" Using existing token: {order.Token_no}")
        
        order.updated_at = datetime.utcnow()
        order.updated_by = current_user.email
        
        db.add(order)
        db.commit()
        db.refresh(order)
        
        print(f" Order picked successfully! Token: {order.Token_no}")
        return {
            "success": True,
            "message": "Order picked successfully", 
            "Token_no": order.Token_no,
            "order_id": order.order_id,
            "status": order.status
        }
        
    except Exception as e:
        db.rollback()
        print(f" Pick order error: {str(e)}")
        import traceback
        print(f" Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Failed to pick order: {str(e)}")

@router.post("/{order_id}/complete")
def complete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Quick complete order"""
    try:
        order = db.get(Order, order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        order.status = OrderStatus.COMPLETED
        order.updated_at = datetime.utcnow()
        order.updated_by = current_user.email
        
        db.add(order)
        db.commit()
        
        return {"message": "Order completed successfully", "Token_no": order.Token_no}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to complete order: {str(e)}")

# Staff dashboard statistics
@router.get("/dashboard/stats")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Get dashboard statistics for staff"""
    try:
        # Total orders count - FIXED: db.execute() instead of db.exec()
        total_orders = db.execute(select(Order)).scalars().all()
        
        # Orders by status - FIXED: db.execute() instead of db.exec()
        pending_orders = db.execute(select(Order).where(Order.status == OrderStatus.PENDING)).scalars().all()
        confirmed_orders = db.execute(select(Order).where(Order.status == OrderStatus.CONFIRMED)).scalars().all()
        in_progress_orders = db.execute(select(Order).where(Order.status == OrderStatus.IN_PROGRESS)).scalars().all()
        completed_orders = db.execute(select(Order).where(Order.status == OrderStatus.COMPLETED)).scalars().all()
        
        return {
            "total_orders": len(total_orders),
            "pending_orders": len(pending_orders),
            "confirmed_orders": len(confirmed_orders),
            "in_progress_orders": len(in_progress_orders),
            "completed_orders": len(completed_orders),
            "today_orders": len([o for o in total_orders if o.created_at.date() == datetime.utcnow().date()])
        }
        
    except Exception as e:
        print(f" Dashboard stats error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard stats: {str(e)}")
    

