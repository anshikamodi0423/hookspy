"""create initial tables

Revision ID: 001
Revises: None
Create Date: 2024-01-01

This migration creates the three core tables:
  - users: registered accounts
  - endpoints: webhook URLs that capture requests
  - captures: the actual captured HTTP requests (with JSONB columns)
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ---------- USERS TABLE ----------
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("username", sa.String(50), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_users_email", "users", ["email"])

    # ---------- ENDPOINTS TABLE ----------
    op.create_table(
        "endpoints",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("slug", sa.String(20), nullable=False, unique=True),
        sa.Column("name", sa.String(100), nullable=False, server_default="My Endpoint"),
        sa.Column(
            "user_id",
            sa.String(36),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_endpoints_slug", "endpoints", ["slug"])
    op.create_index("ix_endpoints_user_id", "endpoints", ["user_id"])

    # ---------- CAPTURES TABLE ----------
    # This is where JSONB columns shine
    op.create_table(
        "captures",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "endpoint_id",
            sa.String(36),
            sa.ForeignKey("endpoints.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("method", sa.String(10), nullable=False),
        sa.Column("headers", postgresql.JSONB, nullable=False, server_default="{}"),
        sa.Column("body", postgresql.JSONB, nullable=True),
        sa.Column("query_params", postgresql.JSONB, nullable=True),
        sa.Column("source_ip", sa.String(45), nullable=True),
        sa.Column("content_length", sa.Integer, nullable=True, server_default="0"),
        sa.Column("content_type", sa.String(255), nullable=True),
        sa.Column(
            "received_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_captures_endpoint_id", "captures", ["endpoint_id"])
    op.create_index("ix_captures_received_at", "captures", ["received_at"])

    # GIN index on body JSONB column — makes @> (contains) queries fast
    # This is what powers the search feature
    op.create_index(
        "ix_captures_body_gin",
        "captures",
        ["body"],
        postgresql_using="gin",
    )


def downgrade() -> None:
    op.drop_table("captures")
    op.drop_table("endpoints")
    op.drop_table("users")
