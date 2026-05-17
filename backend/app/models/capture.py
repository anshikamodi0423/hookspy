"""
Capture model — stores every incoming webhook request.

This is the core of HookSpy. When a webhook hits an endpoint URL,
we capture EVERYTHING about that HTTP request and store it here.

KEY DESIGN DECISION: JSONB columns for headers and body.

WHY JSONB INSTEAD OF REGULAR TEXT/VARCHAR?
- JSONB stores JSON as a binary format PostgreSQL can search INSIDE
- You can query like: WHERE body @> '{"event": "payment.success"}'
  This finds all captures where the body contains that key-value pair
- You can index JSONB columns for fast searches
- Regular TEXT would require loading the entire string and parsing it in Python
- JSONB lets PostgreSQL do the heavy lifting

This is something most students never use, and interviewers love asking about.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Capture(Base):
    __tablename__ = "captures"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    # Which endpoint received this request
    endpoint_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("endpoints.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # HTTP method: GET, POST, PUT, DELETE, PATCH, etc.
    method: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    # Full request headers stored as JSONB
    # Example: {"Content-Type": "application/json", "X-Stripe-Signature": "..."}
    headers: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    # Request body stored as JSONB
    # For JSON payloads: {"event": "payment.success", "amount": 4999}
    # For non-JSON: {"_raw": "form-data-here", "_content_type": "application/x-www-form-urlencoded"}
    body: Mapped[dict] = mapped_column(
        JSONB,
        nullable=True,
        default=dict,
    )

    # Query string parameters as JSONB
    # Example: ?status=active&page=2 → {"status": "active", "page": "2"}
    query_params: Mapped[dict] = mapped_column(
        JSONB,
        nullable=True,
        default=dict,
    )

    # Source IP address of the sender
    source_ip: Mapped[str] = mapped_column(
        String(45),  # 45 chars = max IPv6 length
        nullable=True,
    )

    # Content length in bytes
    content_length: Mapped[int] = mapped_column(
        Integer,
        nullable=True,
        default=0,
    )

    # Content type header (stored separately for easy filtering)
    content_type: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
    )

    # When the request was received (server timestamp)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        index=True,  # Index for sorting by time
    )

    # Relationship
    endpoint = relationship("Endpoint", back_populates="captures")

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization and SSE streaming."""
        return {
            "id": self.id,
            "endpoint_id": self.endpoint_id,
            "method": self.method,
            "headers": self.headers,
            "body": self.body,
            "query_params": self.query_params,
            "source_ip": self.source_ip,
            "content_length": self.content_length,
            "content_type": self.content_type,
            "received_at": self.received_at.isoformat() if self.received_at else None,
        }
