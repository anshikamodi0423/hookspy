"""
Auth router — handles user registration, login, and token refresh.

ENDPOINTS:
  POST /api/auth/signup   — Create a new account
  POST /api/auth/login    — Get access + refresh tokens
  POST /api/auth/refresh  — Get a new access token using refresh token
  GET  /api/auth/me       — Get current user info
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    get_current_user,
)
from app.models.user import User

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ---------- Request/Response schemas ----------
# Pydantic models validate incoming JSON automatically.
# If someone sends {"email": 123}, FastAPI returns a 422 error.

class SignupRequest(BaseModel):
    email: EmailStr        # Validates email format
    username: str          # Any string
    password: str          # Any string (add length validation in production)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: str
    email: str
    username: str


# ---------- Routes ----------

@router.post("/signup", response_model=TokenResponse, status_code=201)
async def signup(req: SignupRequest, db: AsyncSession = Depends(get_db)):
    """
    Create a new user account.
    Returns access + refresh tokens so they're logged in immediately.
    """
    # Check if email already exists
    existing = await db.execute(
        select(User).where(User.email == req.email)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    # Check if username already exists
    existing_username = await db.execute(
        select(User).where(User.username == req.username)
    )
    if existing_username.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="Username already taken",
        )

    # Create the user
    user = User(
        email=req.email,
        username=req.username,
        hashed_password=hash_password(req.password),
    )
    db.add(user)
    await db.flush()  # Get the user.id

    # Return tokens
    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate with email + password.
    Returns new access + refresh tokens.
    """
    result = await db.execute(
        select(User).where(User.email == req.email)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(req: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """
    Get a new access token using a valid refresh token.
    The frontend calls this when the access token expires.
    """
    user_id = decode_refresh_token(req.refresh_token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    # Verify user still exists
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return TokenResponse(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(get_current_user)):
    """Get the current authenticated user's info."""
    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
    )
