from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    uuid = Column(String, unique=True, index=True)
    created_date = Column(DateTime, default=func.now())
    
    users = relationship("User", back_populates="admin")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admins.id"))
    first_name = Column(String, index=True)
    last_name = Column(String, index=True)
    mobile = Column(String, index=True)
    location = Column(String)
    created_date = Column(DateTime, default=func.now())
    updated_date = Column(DateTime, default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    admin = relationship("Admin", back_populates="users")
    records = relationship("UserRecord", back_populates="user")

class UserRecord(Base):
    __tablename__ = "user_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_type = Column(String, index=True)
    quantity = Column(Integer)
    weight = Column(Float)
    tax = Column(Float)
    created_date = Column(DateTime, default=func.now())
    
    user = relationship("User", back_populates="records")