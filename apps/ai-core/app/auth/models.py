from enum import Enum
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserRole(str, Enum):
    ADMIN = "admin"
    FINANCE = "finance"
    EMPLOYEE = "employee"

class AuthUser(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool = True
    created_at: Optional[datetime] = None
    
    # Permissions based on role
    def get_permissions(self) -> List[str]:
        base_permissions = ["chat:basic", "view:dashboard"]
        
        if self.role == UserRole.ADMIN:
            return base_permissions + [
                "chat:advanced",
                "view:all_data",
                "manage:users",
                "manage:system",
                "access:financial_data",
                "access:hr_data",
                "export:data"
            ]
        elif self.role == UserRole.FINANCE:
            return base_permissions + [
                "chat:advanced",
                "view:financial_data",
                "access:financial_data",
                "generate:reports",
                "export:financial_data"
            ]
        elif self.role == UserRole.EMPLOYEE:
            return base_permissions + [
                "view:own_data",
                "chat:limited"
            ]
        
        return base_permissions
    
    def can(self, permission: str) -> bool:
        """Check if user has specific permission"""
        return permission in self.get_permissions()

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUser
    expires_in: int = 3600  # 1 hour

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[UserRole] = None
