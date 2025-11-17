from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.order import OrderStatus 
from enum import Enum
from schemas.order_item import OrderItemCreate, OrderItemResponse,OrderItemUpdate

class ServiceType(str, Enum):
    WASH_IRON = "wash_iron"
    DRY_CLEANING = "dry_cleaning"
    WASH_ONLY = "wash_only"
    IRON_ONLY = "iron_only"


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    # IN_PROGRESS = "in_progress"  # Add this if missing
    PICKED_UP = "picked_up"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DELIVERED = "delivered"

class OrderBase(BaseModel):
    address_line1: Optional[str] = None 
    address_line2: Optional[str] = None  
    city: Optional[str] = None   
    state: Optional[str] = None   
    pincode: Optional[str] = None   
    status: Optional[OrderStatus] = OrderStatus.PENDING

# class OrderCreate(OrderBase):
#     service: ServiceType
#     items: List[OrderItemCreate]
    
#     @validator("items")
#     def validate_items_not_empty(cls, v):
#         if not v or len(v) == 0:
#             raise ValueError("At least one item is required in the order")
#         return v

class OrderCreate(BaseModel):
    service: str
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    state: str
    pincode: str
    items: List[OrderItemCreate]
    Token_no: Optional[str] = None  
    customer_name: Optional[str] = None  
    customer_mobile: Optional[str] = None 
    
    class Config:
        from_attributes = True

        

class StaffOrderCreate(BaseModel):
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None 
    state: Optional[str] = None   
    pincode: Optional[str] = None  
    landmark: Optional[str] = None
    status: Optional[OrderStatus] = OrderStatus.PENDING
    service: ServiceType
    items: List[OrderItemCreate]

    @validator("items")
    def validate_items_not_empty(cls, v):
        if not v or len(v) == 0:
            raise ValueError("At least one item is required in the order")
        return v
# In your schemas/order.py - update OrderUpdate class
class OrderUpdate(BaseModel):
    # Order fields
    status: Optional[OrderStatus] = None
    service: Optional[ServiceType] = None
    Token_no: Optional[str] = None
    
    # Address fields
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    
    # User fields (for staff/admin to update customer info)
    name: Optional[str] = None
    mobile: Optional[str] = None
    
    # Additional fields
    delivery_agent_id: Optional[int] = None
    priority: Optional[str] = None
    special_instructions: Optional[str] = None
    
    # ✅ ADD THIS: Order items for updating
    items: Optional[List[dict]] = None  # Use dict instead of OrderItemUpdate for flexibility

    model_config = {
        "use_enum_values": True,
        "arbitrary_types_allowed": True
    }
# FIXED OrderResponse Schema
class OrderResponse(OrderBase):
    order_id: int
    user_id: int
    address_id: int
    Token_no: str
    service: ServiceType
    status: OrderStatus
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
    
    user_name: Optional[str] = None
    user_mobile: Optional[str] = None
    address_details: Optional[dict] = None
    items: List[OrderItemResponse] = []
    order_items: List[OrderItemResponse] = []
    
    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        # Get the basic object data
        data = super().from_orm(obj)
        
        # If we have address relationship, populate address_details
        if hasattr(obj, 'address') and obj.address:
            data.address_details = {
                "address_line1": obj.address.address_line1,
                "address_line2": obj.address.address_line2,
                "city": obj.address.city,
                "state": obj.address.state,
                "pincode": obj.address.pincode,
            }
        
        # If we have user relationship, populate user details
        if hasattr(obj, 'user') and obj.user:
            data.user_name = obj.user.name
            data.user_mobile = obj.user.mobile_no
        
        # Populate items if order items relationship exists
        if hasattr(obj, 'items') and obj.items:
            data.items = [OrderItemResponse.from_orm(item) for item in obj.items]
            data.order_items = data.items

        return data
    

class UserOrdersResponse(BaseModel):
    orders: List[OrderResponse]
    total_orders: int
    user_details: Optional[dict] = None
    
    class Config:
        from_attributes = True