from fastapi import APIRouter, HTTPException, Depends, status
from datetime import timedelta
from typing import List

try:
    from ..auth.models import LoginRequest, LoginResponse, AuthUser, UserRole
    from ..auth.auth import (
        authenticate_user, 
        create_access_token, 
        get_current_active_user,
        require_role,
        ACCESS_TOKEN_EXPIRE_MINUTES,
        DEMO_USERS
    )
except ImportError:
    from auth.models import LoginRequest, LoginResponse, AuthUser, UserRole
    from auth.auth import (
        authenticate_user, 
        create_access_token, 
        get_current_active_user,
        require_role,
        ACCESS_TOKEN_EXPIRE_MINUTES,
        DEMO_USERS
    )

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=LoginResponse)
async def login(login_request: LoginRequest):
    """Login with username and password"""
    user = authenticate_user(login_request.username, login_request.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": user.username,
            "user_id": user.id,
            "role": user.role.value
        },
        expires_delta=access_token_expires
    )
    
    return LoginResponse(
        access_token=access_token,
        user=user,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@router.get("/me", response_model=AuthUser)
async def get_current_user_info(current_user: AuthUser = Depends(get_current_active_user)):
    """Get current user information"""
    return current_user

@router.get("/demo-users")
async def get_demo_users():
    """Get list of demo users for testing (remove in production)"""
    demo_user_list = []
    for username, user_data in DEMO_USERS.items():
        demo_user_list.append({
            "username": username,
            "password": user_data["password"],
            "role": user_data["role"].value,
            "full_name": user_data["full_name"]
        })
    
    return {
        "message": "Demo users for testing (remove in production)",
        "users": demo_user_list
    }

@router.get("/permissions")
async def get_user_permissions(current_user: AuthUser = Depends(get_current_active_user)):
    """Get current user's permissions"""
    return {
        "user": current_user.username,
        "role": current_user.role.value,
        "permissions": current_user.get_permissions()
    }

@router.get("/admin-only")
async def admin_only_endpoint(current_user: AuthUser = Depends(require_role(UserRole.ADMIN))):
    """Example admin-only endpoint"""
    return {
        "message": "This is an admin-only endpoint",
        "user": current_user.username,
        "role": current_user.role.value
    }

@router.get("/finance-or-admin")
async def finance_or_admin_endpoint(
    current_user: AuthUser = Depends(require_role(UserRole.FINANCE, UserRole.ADMIN))
):
    """Example endpoint for finance or admin users"""
    return {
        "message": "This endpoint is accessible by finance and admin users",
        "user": current_user.username,
        "role": current_user.role.value
    }
