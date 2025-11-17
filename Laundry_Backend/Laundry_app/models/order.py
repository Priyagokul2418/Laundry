from sqlmodel import SQLModel, Field, Column, Relationship
from typing import Optional, List
from datetime import datetime
from enum import Enum
from sqlalchemy.dialects.mysql import ENUM as MySQLEnum

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PICKED_UP= "picked_up"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DELIVERED = "delivered"

class ServiceType(str, Enum):
    WASH_IRON = "wash_iron"
    DRY_CLEANING = "dry_cleaning"
    WASH_ONLY = "wash_only"
    IRON_ONLY = "iron_only"

class Order(SQLModel, table=True):
    __tablename__ = "orders"
    
    order_id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.user_id")
    address_id: int = Field(foreign_key="addresses.address_id")
    Token_no: str = Field(max_length=50, unique=True, index=True)
    # service: ServiceType = Field(sa_column=Column(MySQLEnum(ServiceType)))  
    service: str = Field()
    status: str = Field(default="pending") 
    # status: OrderStatus = Field(sa_column=Column(MySQLEnum(OrderStatus)))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: Optional[str] = Field(default=None, max_length=150)
    updated_by: Optional[str] = Field(default=None, max_length=150)

    #  Relationships
    user: Optional["User"] = Relationship(back_populates="orders")  #  Order-User relationship
    address: Optional["Address"] = Relationship(back_populates="orders")  #  Order-Address relationship
    items: List["OrderItem"] = Relationship(back_populates="order", cascade_delete=True)  #  Order-OrderItem relationship




# # models/order.py
# class Order(SQLModel, table=True):
#     __tablename__ = "orders"
    
#     order_id: Optional[int] = Field(default=None, primary_key=True)
#     user_id: int = Field(foreign_key="users.user_id")  # Customer who placed order
#     address_id: int = Field(foreign_key="addresses.address_id")
#     Token_no: str = Field(max_length=50, unique=True, index=True)
#     service: ServiceType
#     status: OrderStatus = Field(default=OrderStatus.PENDING)
    
#     # ✅ FIX: Add delivery_agent_id with explicit relationship
#     delivery_agent_id: Optional[int] = Field(default=None, foreign_key="users.user_id")
    
#     created_at: datetime = Field(default_factory=datetime.utcnow)
#     updated_at: datetime = Field(default_factory=datetime.utcnow)
#     created_by: Optional[str] = Field(default=None, max_length=255)
#     updated_by: Optional[str] = Field(default=None, max_length=255)

#     # ✅ FIX: Explicit relationships with foreign_keys
#     user: "User" = Relationship(
#         back_populates="orders",
#         sa_relationship_kwargs={"foreign_keys": "[Order.user_id]"}
#     )
    
#     # ✅ FIX: Delivery agent relationship
#     delivery_agent: Optional["User"] = Relationship(
#         back_populates="delivery_orders",
#         sa_relationship_kwargs={"foreign_keys": "[Order.delivery_agent_id]"}
#     )
    
#     address: "Address" = Relationship(back_populates="orders")
#     items: List["OrderItem"] = Relationship(back_populates="order")