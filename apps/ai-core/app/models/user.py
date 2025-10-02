from sqlalchemy import Column, String, Boolean, Enum
from .base import BaseModel
import enum

class UserRole(enum.Enum):
    ADMIN = "admin"
    FINANCE = "finance"
    EMPLOYEE = "employee"

class User(BaseModel):
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.EMPLOYEE)
    is_active = Column(Boolean, default=True)
    hashed_password = Column(String(255), nullable=False)
