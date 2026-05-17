"""
Captures router — list, filter, and search captured webhook requests.

ENDPOINTS:
  GET /api/captures/{endpoint_id}            — List captures (with filters)
  GET /api/captures/{endpoint_id}/{capture_id} — Get one capture

FILTERING EXAMPLES:
  ?method=POST               — Only POST requests
  ?content_type=application/json — Only JSON payloads
  ?search=payment            — Full-text search in body (JSONB containment)
  ?limit=50&offset=0         — Pagination

The JSONB search is the most interesting part — PostgreSQL can search
INSIDE the JSON body without loading it into Python.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, cast, String
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.endpoint import Endpoint
from app.models.capture import Capture

router = APIRouter(prefix="/api/captures", tags=["captures"])


@router.get("/{endpoint_id}")
async def list_captures(
    endpoint_id: str,
    method: Optional[str] = Query(None, description="Filter by HTTP method"),
    content_type: Optional[str] = Query(None, description="Filter by content type"),
    search: Optional[str] = Query(None, description="Search within body JSON"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List captures for an endpoint with optional filters.
    
    The search parameter is special — it uses PostgreSQL's JSONB
    text search by casting the JSONB body column to text and using ILIKE.
    """
    # Verify the endpoint belongs to this user
    ep_result = await db.execute(
        select(Endpoint).where(
            Endpoint.id == endpoint_id,
            Endpoint.user_id == user.id,
        )
    )
    if not ep_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Endpoint not found")

    # Build the query
    query = (
        select(Capture)
        .where(Capture.endpoint_id == endpoint_id)
        .order_by(Capture.received_at.desc())
    )

    # Apply filters
    if method:
        query = query.where(Capture.method == method.upper())
    if content_type:
        query = query.where(Capture.content_type.ilike(f"%{content_type}%"))
    if search:
        # Cast JSONB to text and search with ILIKE (case-insensitive)
        # This lets users search for any string inside the JSON body
        query = query.where(
            cast(Capture.body, String).ilike(f"%{search}%")
        )

    # Get total count (for pagination info)
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # Apply pagination
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    captures = result.scalars().all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "captures": [c.to_dict() for c in captures],
    }


@router.get("/{endpoint_id}/{capture_id}")
async def get_capture(
    endpoint_id: str,
    capture_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single capture by ID."""
    # Verify ownership
    ep_result = await db.execute(
        select(Endpoint).where(
            Endpoint.id == endpoint_id,
            Endpoint.user_id == user.id,
        )
    )
    if not ep_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Endpoint not found")

    result = await db.execute(
        select(Capture).where(
            Capture.id == capture_id,
            Capture.endpoint_id == endpoint_id,
        )
    )
    capture = result.scalar_one_or_none()

    if not capture:
        raise HTTPException(status_code=404, detail="Capture not found")

    return capture.to_dict()
