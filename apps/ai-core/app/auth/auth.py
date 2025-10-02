from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from .models import AuthUser, UserRole, TokenData

# Simple secret key for JWT (in production, use environment variable)
SECRET_KEY = "agentic-erp-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Hardcoded users for demo (in production, use database)
DEMO_USERS: Dict[str, Dict[str, Any]] = {
    "admin": {
        "id": 1,
        "username": "admin",
        "email": "admin@agenticherp.com",
        "full_name": "System Administrator",
        "role": UserRole.ADMIN,
        "password": "admin123",  # In production, use hashed passwords
        "is_active": True,
        "created_at": datetime.utcnow()
    },
    "finance": {
        "id": 2,
        "username": "finance",
        "email": "finance@agenticherp.com", 
        "full_name": "Finance Manager",
        "role": UserRole.FINANCE,
        "password": "finance123",
        "is_active": True,
        "created_at": datetime.utcnow()
    },
    "employee": {
        "id": 3,
        "username": "employee",
        "email": "employee@agenticherp.com",
        "full_name": "John Employee",
        "role": UserRole.EMPLOYEE,
        "password": "employee123",
        "is_active": True,
        "created_at": datetime.utcnow()
    }
}

security = HTTPBearer(auto_error=False)

def authenticate_user(username: str, password: str) -> Optional[AuthUser]:
    """Authenticate user with username and password"""
    user_data = DEMO_USERS.get(username)
    if not user_data:
        return None
    
    # Simple password check (in production, use proper password hashing)
    if user_data["password"] != password:
        return None
    
    # Create AuthUser object (exclude password)
    user_dict = {k: v for k, v in user_data.items() if k != "password"}
    return AuthUser(**user_dict)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[TokenData]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        role: str = payload.get("role")
        
        if username is None:
            return None
            
        return TokenData(username=username, user_id=user_id, role=UserRole(role))
    except jwt.PyJWTError:
        return None

def get_user_by_username(username: str) -> Optional[AuthUser]:
    """Get user by username"""
    user_data = DEMO_USERS.get(username)
    if not user_data:
        return None
    
    user_dict = {k: v for k, v in user_data.items() if k != "password"}
    return AuthUser(**user_dict)

async def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[AuthUser]:
    """Get current authenticated user from JWT token"""
    if not credentials:
        return None
    
    token_data = verify_token(credentials.credentials)
    if not token_data:
        return None
    
    user = get_user_by_username(token_data.username)
    if not user:
        return None
    
    return user

async def get_current_active_user(current_user: AuthUser = Depends(get_current_user)) -> AuthUser:
    """Get current active user (required authentication)"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return current_user

def require_role(*allowed_roles: UserRole):
    """Decorator to require specific roles"""
    def role_checker(current_user: AuthUser = Depends(get_current_active_user)) -> AuthUser:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[role.value for role in allowed_roles]}"
            )
        return current_user
    
    return role_checker

def require_permission(permission: str):
    """Decorator to require specific permission"""
    def permission_checker(current_user: AuthUser = Depends(get_current_active_user)) -> AuthUser:
        if not current_user.can(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required permission: {permission}"
            )
        return current_user
    
    return permission_checker
