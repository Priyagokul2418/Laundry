from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from models.pickup_delivery import ServiceType, ServiceStatus
from enum import Enum

class ServiceType(str, Enum):
    PICKUP = "PICKUP"            
    DELIVERY = "DELIVERY"

class ServiceStatus(str, Enum):
    SCHEDULED = "SCHEDULED"
    PENDING = "PENDING"        
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED" 
    CANCELLED = "CANCELLED"

class PickupDeliveryBase(BaseModel):
    order_id: int
    service_type: str
    scheduled_date: datetime
    notes: Optional[str] = None

    model_config = {
        "arbitrary_types_allowed": True
    }

class PickupDeliveryCreate(PickupDeliveryBase):
    pass

class PickupDeliveryUpdate(BaseModel):
    actual_date: Optional[datetime] = None
    status: Optional[ServiceStatus] = None
    notes: Optional[str] = None
    pickup_at: Optional[datetime] = None
    picked_at: Optional[datetime] = None  
    delivered_at: Optional[datetime] = None 

    model_config = {
        "arbitrary_types_allowed": True
    }
class PickupDeliveryResponse(PickupDeliveryBase):
    id: int
    actual_date: Optional[datetime] = None
    pickup_at: Optional[datetime]
    picked_at: Optional[datetime]  
    delivered_at: Optional[datetime]
    status: ServiceStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True