"""Authentication and authorization utilities."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Annotated

from app.utils.database import get_db
from app.models import User, UserRole
from app.security.jwt import decode_token
from app.utils.logging import get_logger

logger = get_logger(__name__)

security = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[Session, Depends(get_db)]
) -> User:
    """
    Get current authenticated user from JWT token.
    
    Args:
        credentials: HTTP authorization credentials
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    token_payload = decode_token(token)
    
    if token_payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = db.query(User).filter(User.id == int(token_payload.sub)).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user


def check_permission(user: User, resource: str, action: str) -> bool:
    """
    Check if user has permission for resource and action.
    
    Args:
        user: User to check permissions for
        resource: Resource type (e.g., "prescription", "patient")
        action: Action type (e.g., "read", "write", "delete")
        
    Returns:
        True if user has permission, False otherwise
    """
    # Admin has full access
    if user.role == UserRole.ADMIN:
        return True
    
    # Supervisor can read prescriptions from their region
    if user.role == UserRole.SUPERVISOR:
        if resource == "prescription" and action == "read":
            return True
        if resource == "patient" and action == "read":
            return True
        return False
    
    # ASHA Worker can manage their own prescriptions and patients
    if user.role == UserRole.ASHA_WORKER:
        if resource in ["prescription", "patient"] and action in ["read", "write"]:
            return True
        return False
    
    return False


def require_role(*allowed_roles: UserRole):
    """
    Dependency to require specific roles.
    
    Args:
        allowed_roles: Roles that are allowed
        
    Returns:
        Dependency function
    """
    async def role_checker(current_user: Annotated[User, Depends(get_current_user)]) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    
    return role_checker
