from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

class AddressBase(BaseModel):
    # address_type: str = "home"
    name: str
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    state: str
    pincode: str
    mobile_no: Optional[str] = None

class AddressCreate(AddressBase):
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    # state: str
    pincode: str
    # is_default: bool = False

    @validator("pincode")
    def check_pincode(cls, v):
        if not v.isdigit() or len(v) != 6:
            raise ValueError("Invalid pincode — must be 6 digits")
        return v

class AddressUpdate(BaseModel):
    # address_type: Optional[str] = None
    name: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    mobile_no: Optional[str] = None
    # is_default: Optional[bool] = None

class AddressResponse(AddressBase):
    address_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    # is_default: bool

    class Config:
        from_attributes = True