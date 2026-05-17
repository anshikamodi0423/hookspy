"""
Endpoint model — a unique URL that captures incoming webhooks.

Each endpoint gets a unique slug like "abc123" so the webhook URL becomes:
    https://hookspy.dev/hook/abc123

Any HTTP request hitting that URL gets captured and stored.
"""

import uuid
import secrets
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def generate_slug() -> str:
    """
    Generate a short, URL-safe random string.
    secrets.token_urlsafe(8) produces ~11 characters like "aB3x_Kq2mNw"
    This is the part that goes in the webhook URL.
    """
    return secrets.token_urlsafe(8)


class Endpoint(Base):
    __tablename__ = "endpoints"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    # The URL slug — this is what makes each endpoint unique
    slug: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        default=generate_slug,
        index=True,  # Index for fast lookups when webhooks come in
    )

    # Human-readable name like "Stripe Payments" or "GitHub PR Events"
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="My Endpoint",
    )

    # Who owns this endpoint
    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Can this endpoint still receive webhooks?
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    owner = relationship("User", back_populates="endpoints")
    captures = relationship(
        "Capture",
        back_populates="endpoint",
        cascade="all, delete-orphan",
        order_by="Capture.received_at.desc()",  # Newest first
    )
