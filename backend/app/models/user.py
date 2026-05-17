"""
User model — stores registered users.

Each user can create multiple webhook endpoints.
Passwords are stored as bcrypt hashes, never in plain text.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    # Primary key — UUID instead of auto-increment integer
    # UUIDs are better because:
    # 1. Can't guess other users' IDs (security)
    # 2. Can generate them without hitting the database
    # 3. Safe to expose in URLs
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,      # No two users can have the same email
        nullable=False,
        index=True,        # Create a database index for fast lookups
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    # Relationship — one user has many endpoints
    # "cascade=all, delete-orphan" means: if we delete a user, delete their endpoints too
    endpoints = relationship(
        "Endpoint",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
