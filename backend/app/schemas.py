from pydantic import BaseModel, validator
from datetime import datetime
from typing import Optional

# Admin Schemas
class AdminCreate(BaseModel):
    name: str

class AdminLogin(BaseModel):
    name: str
    uuid: str

class AdminResponse(BaseModel):
    id: int
    name: str
    uuid: str
    created_date: datetime
    
    class Config:
        from_attributes = True

# User Schemas
class UserCreate(BaseModel):
    first_name: str
    last_name: str
    mobile: str
    location: str
    
    @validator('mobile')
    def validate_mobile(cls, v):
        if not v.isdigit() or len(v) != 10:
            raise ValueError('Mobile must be 10 digits')
        return v

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    mobile: Optional[str] = None
    location: Optional[str] = None
    
    @validator('mobile')
    def validate_mobile(cls, v):
        if v and (not v.isdigit() or len(v) != 10):
            raise ValueError('Mobile must be 10 digits')
        return v

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    mobile: str
    location: str
    created_date: datetime
    updated_date: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

# User Record Schemas
class UserRecordCreate(BaseModel):
    product_type: str
    quantity: int
    weight: float
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v
    
    @validator('weight')
    def validate_weight(cls, v):
        if v <= 0:
            raise ValueError('Weight must be positive')
        return v

class UserRecordUpdate(BaseModel):
    product_type: Optional[str] = None
    quantity: Optional[int] = None
    weight: Optional[float] = None
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Quantity must be positive')
        return v
    
    @validator('weight')
    def validate_weight(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Weight must be positive')
        return v

class UserRecordResponse(BaseModel):
    id: int
    product_type: str
    quantity: int
    weight: float
    tax: float
    created_date: datetime
    
    class Config:
        from_attributes = True