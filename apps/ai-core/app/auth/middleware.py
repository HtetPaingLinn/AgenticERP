from fastapi import Request, HTTPException, status
from fastapi.security.utils import get_authorization_scheme_param
from .auth import verify_token, get_user_by_username

async def auth_middleware(request: Request, call_next):
    """Authentication middleware for FastAPI"""
    
    # Skip auth for certain paths
    skip_auth_paths = [
        "/health",
        "/docs",
        "/openapi.json",
        "/auth/login",
        "/auth/demo-users"
    ]
    
    if request.url.path in skip_auth_paths:
        response = await call_next(request)
        return response
    
    # Extract token from Authorization header
    authorization = request.headers.get("Authorization")
    scheme, token = get_authorization_scheme_param(authorization)
    
    if authorization and scheme.lower() == "bearer":
        # Verify token and add user to request state
        token_data = verify_token(token)
        if token_data:
            user = get_user_by_username(token_data.username)
            if user and user.is_active:
                request.state.user = user
            else:
                request.state.user = None
        else:
            request.state.user = None
    else:
        request.state.user = None
    
    response = await call_next(request)
    return response
