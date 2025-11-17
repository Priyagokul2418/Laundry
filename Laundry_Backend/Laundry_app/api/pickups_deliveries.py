from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List

from db.session import get_db
from models.pickup_delivery import PickupDelivery, ServiceType, ServiceStatus
from schemas.pickup_delivery import PickupDeliveryCreate, PickupDeliveryResponse, PickupDeliveryUpdate
from dependencies.auth import get_current_user, get_current_staff_user
from models.user import User
from datetime import datetime
from crud import crud_pickup_delivery
router = APIRouter()

# @router.post("/", response_model=PickupDeliveryResponse)
# def create_pickup_delivery(
#     pd_data: PickupDeliveryCreate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):
#     try:
#         print(f"🎯 Creating pickup/delivery")
        
#         # Create without refresh
#         db_pd = PickupDelivery(
#             order_id=pd_data.order_id,
#             type=pd_data.type,
#             scheduled_date=pd_data.scheduled_date,
#             status="SCHEDULED",
#             assigned_to=pd_data.assigned_to,
#             notes=pd_data.notes,
#             created_by=current_user.email
#         )
        
#         db.add(db_pd)
#         db.commit()
        
#         # Return the object without refresh
#         return db_pd
        
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(status_code=500, detail=f"Failed to create pickup/delivery: {str(e)}")

from fastapi import HTTPException
import traceback
from sqlalchemy.exc import SQLAlchemyError

@router.post("/", response_model=PickupDeliveryResponse)
def create_pickup_delivery(
    request: PickupDeliveryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print("🎯 ENDPOINT REACHED!")
    print("👤 User:", current_user.name, "ID:", current_user.user_id)
        
        # Just return success to test if endpoint works
    # return {"message": "Endpoint working", "user": current_user.name}
    
    try:
        print("🔍 DEBUG: Checking schema vs model compatibility")
    
        # Print schema fields
        print("📋 PickupDeliveryCreate schema fields:", list(request.dict().keys()))
        
        # Print model fields  
        print("🏗️ PickupDelivery model columns:", [column.name for column in PickupDelivery.__table__.columns])
        
        # Check what data we're receiving
        print("🎯 Received data:", request.dict())
        
        new_pickup = PickupDelivery(**request.dict())
        db.add(new_pickup)
        db.commit()
        db.refresh(new_pickup)
        
        return {"message": "Success", "data": new_pickup}
        
    except SQLAlchemyError as e:
        db.rollback()
        print("❌ DATABASE ERROR:", str(e))
        print("🔍 FULL ERROR TRACEBACK:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    
    except Exception as e:
        db.rollback()
        print("�️ GENERAL ERROR:", str(e))
        print("🔍 FULL ERROR TRACEBACK:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get("/", response_model=List[PickupDeliveryResponse])
def read_pickups_deliveries(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role in ["staff", "admin"]:
        statement = select(PickupDelivery).offset(skip).limit(limit)
    else:
        # Users can only see pickup/deliveries for their own orders
        from models.order import Order
        statement = select(PickupDelivery).join(Order).where(Order.user_id == current_user.user_id).offset(skip).limit(limit)
    
    pds = db.exec(statement).all()
    return pds

@router.get("/{pd_id}", response_model=PickupDeliveryResponse)
def read_pickup_delivery(
    pd_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    pd = db.get(PickupDelivery, pd_id)
    if not pd:
        raise HTTPException(status_code=404, detail="Pickup/Delivery not found")
    
    # Check if user has access
    if current_user.role not in ["staff", "admin"]:
        from models.order import Order
        order = db.get(Order, pd.order_id)
        if order.user_id != current_user.user_id:
            raise HTTPException(status_code=403, detail="Not enough permissions")
    
    return pd

@router.put("/{pd_id}", response_model=PickupDeliveryResponse)
def update_pickup_delivery(
    pd_id: int,
    pd_update: PickupDeliveryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    pd = db.get(PickupDelivery, pd_id)
    if not pd:
        raise HTTPException(status_code=404, detail="Pickup/Delivery not found")
    
    for key, value in pd_update.dict(exclude_unset=True).items():
        setattr(pd, key, value)
    
    db.add(pd)
    db.commit()
    db.refresh(pd)
    return pd


@router.post("/{pickup_id}/mark-picked", response_model=PickupDeliveryResponse)
def mark_as_picked_up(
    pickup_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Mark pickup as picked up with timestamp"""
    pickup = crud_pickup_delivery.mark_picked_up(db, pickup_id)
    if not pickup:
        raise HTTPException(status_code=404, detail="Pickup not found or not a pickup service")
    return pickup

@router.post("/{delivery_id}/mark-delivered", response_model=PickupDeliveryResponse)
def mark_as_delivered(
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Mark delivery as delivered with timestamp"""
    delivery = crud_pickup_delivery.mark_delivered(db, delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found or not a delivery service")
    return delivery

@router.get("/order/{order_id}", response_model=List[PickupDeliveryResponse])
def get_by_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_staff_user)
):
    """Get all pickup/delivery schedules for an order"""
    pickups = crud_pickup_delivery.get_by_order(db, order_id)
    return pickups