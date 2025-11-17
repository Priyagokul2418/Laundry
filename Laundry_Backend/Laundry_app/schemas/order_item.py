from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
from models.order_item import OrderItemStatus, ServiceType, CategoryName, ProductName

class OrderItemBase(BaseModel):
    category_name: CategoryName
    product_name: ProductName
    quantity: int 
    service: ServiceType
    status: Optional[OrderItemStatus] = OrderItemStatus.PROCESSED

    @field_validator('category_name')
    def validate_category_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Category name is required')
        return v.strip()
    
    @field_validator('product_name') 
    def validate_product_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Product name is required')
        return v.strip()
    
    model_config = {  
        "use_enum_values": True,
        "arbitrary_types_allowed": True
    }
class OrderItemCreate(OrderItemBase):
    pass

class OrderItemUpdate(BaseModel):
    category_name: Optional[CategoryName] = None
    product_name: Optional[ProductName] = None
    quantity: Optional[int] = None
    service: Optional[ServiceType] = None
    status: Optional[OrderItemStatus] = None

    model_config = {
        "use_enum_values": True,
        "arbitrary_types_allowed": True
    }
    
class OrderItemResponse(OrderItemBase):
    order_item_id: int
    order_id: int
    status: OrderItemStatus
    created_at: datetime
    updated_at: datetime

    model_config = {
        "use_enum_values": True,
        "arbitrary_types_allowed": True
    }