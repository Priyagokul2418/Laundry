from typing import Optional
from datetime import datetime
from pydantic import BaseModel, constr, EmailStr, Field, field_validator
from models.user import UserRole as ModelUserRole, UserStatus as ModelUserStatus

class UserBase(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: str
    mobile_no: str 
    status: str

class UserCreate(UserBase):
    password: str

    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        return v
    
class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile_no: Optional[str] = None
    status: Optional[str] = None

class UserResponse(UserBase):
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    name: Optional[str] = None 
    mobile_no: Optional[str] = None
    # password: str
    role: Optional[str] = None
    
class Token(BaseModel):
    access_token: str
    token_type: str
    # role: str = None

class TokenData(BaseModel):
    user_id: Optional[int] = None
    email: Optional[str] = None
    role: Optional[str] = None

class OTPVerify(BaseModel):
    mobile_no: str
    # otp: constr(min_length=4, max_length=4)
    otp: str
    

class PasswordReset(BaseModel):
    mobile_no: str
    new_password: str
    confirm_password: str
    reset_token: str

    @field_validator("new_password")
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        return v
    
    @field_validator("confirm_password")
    def passwords_match(cls, v, info):
        new_password = info.data.get("new_password")
        if new_password and v != new_password:
            raise ValueError("Passwords do not match.")
        return v