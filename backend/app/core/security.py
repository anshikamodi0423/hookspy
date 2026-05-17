"""
JWT (JSON Web Token) authentication.

HOW JWT AUTH WORKS:
1. User signs up / logs in → server creates two tokens:
   - Access Token: short-lived (30 min), used for every API request
   - Refresh Token: long-lived (7 days), used only to get new access tokens
2. Frontend stores both tokens in localStorage
3. Every API request includes the access token in the Authorization header
4. When access token expires, frontend uses refresh token to get a new one
5. If refresh token expires, user must log in again

WHY TWO TOKENS?
- If someone steals your access token, it only works for 30 minutes
- The refresh token is sent less often, so it's harder to steal
- This is industry standard — Stripe, GitHub, Google all do this
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db

# Password hashing — bcrypt is the standard
# It automatically handles salting (adding random bytes to prevent rainbow table attacks)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# This tells FastAPI to look for "Authorization: Bearer <token>" header
bearer_scheme = HTTPBearer()


def hash_password(password: str) -> str:
    """Hash a plain text password. Never store plain passwords."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if a plain password matches the stored hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: str) -> str:
    """Create a short-lived access token."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": user_id,      # "sub" = subject (who the token is for)
        "exp": expire,        # "exp" = expiration time
        "type": "access",     # Custom claim to distinguish token types
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")


def create_refresh_token(user_id: str) -> str:
    """Create a long-lived refresh token."""
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": user_id,
        "exp": expire,
        "type": "refresh",
    }
    return jwt.encode(payload, settings.JWT_REFRESH_SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> Optional[str]:
    """
    Decode and validate an access token.
    Returns the user_id if valid, None if invalid/expired.
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "access":
            return None
        return payload.get("sub")
    except JWTError:
        return None


def decode_refresh_token(token: str) -> Optional[str]:
    """Decode and validate a refresh token."""
    try:
        payload = jwt.decode(
            token, settings.JWT_REFRESH_SECRET_KEY, algorithms=["HS256"]
        )
        if payload.get("type") != "refresh":
            return None
        return payload.get("sub")
    except JWTError:
        return None


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    """
    FastAPI dependency — extracts and validates the JWT from the request.
    
    Usage in any route:
        @router.get("/something")
        async def my_route(user = Depends(get_current_user)):
            # user is now the authenticated User object
    """
    from app.models.user import User  # Import here to avoid circular imports

    token = credentials.credentials
    user_id = decode_access_token(token)

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    return user
