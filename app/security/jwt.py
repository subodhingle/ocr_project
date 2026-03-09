"""JWT token handling."""
from datetime import datetime, timedelta
from typing import Dict, Any
from jose import JWTError, jwt

from app.utils.config import settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class TokenPayload:
    """Token payload structure."""
    def __init__(self, sub: str, username: str, role: str, exp: int):
        self.sub = sub
        self.username = username
        self.role = role
        self.exp = exp


def create_access_token(data: Dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create JWT access token.
    
    Args:
        data: Data to encode in token
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


def verify_token(token: str) -> Dict[str, Any] | None:
    """
    Verify JWT token.
    
    Args:
        token: JWT token to verify
        
    Returns:
        Decoded token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        logger.warning(f"Token verification failed: {e}")
        return None


def decode_token(token: str) -> TokenPayload | None:
    """
    Decode JWT token to TokenPayload.
    
    Args:
        token: JWT token to decode
        
    Returns:
        TokenPayload or None if invalid
    """
    payload = verify_token(token)
    if payload is None:
        return None
    
    try:
        return TokenPayload(
            sub=payload.get("sub"),
            username=payload.get("username"),
            role=payload.get("role"),
            exp=payload.get("exp")
        )
    except Exception as e:
        logger.error(f"Failed to decode token payload: {e}")
        return None
