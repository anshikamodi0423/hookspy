"""
Endpoints router — create, list, update, delete webhook endpoints.

ENDPOINTS:
  GET    /api/endpoints          — List all my endpoints
  POST   /api/endpoints          — Create a new endpoint
  GET    /api/endpoints/{id}     — Get one endpoint
  PATCH  /api/endpoints/{id}     — Update endpoint name/active status
  DELETE /api/endpoints/{id}     — Delete endpoint and all its captures
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.endpoint import Endpoint
from app.models.capture import Capture

router = APIRouter(prefix="/api/endpoints", tags=["endpoints"])


# ---------- Schemas ----------

class CreateEndpointRequest(BaseModel):
    name: str = "My Endpoint"

class UpdateEndpointRequest(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None

class EndpointResponse(BaseModel):
    id: str
    slug: str
    name: str
    is_active: bool
    webhook_url: str       # The full URL to give to external services
    capture_count: int     # How many requests have been captured
    created_at: str


# ---------- Routes ----------

@router.get("", response_model=list[EndpointResponse])
async def list_endpoints(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all endpoints belonging to the current user."""
    # Query endpoints with capture count
    result = await db.execute(
        select(
            Endpoint,
            func.count(Capture.id).label("capture_count"),
        )
        .outerjoin(Capture, Capture.endpoint_id == Endpoint.id)
        .where(Endpoint.user_id == user.id)
        .group_by(Endpoint.id)
        .order_by(Endpoint.created_at.desc())
    )

    endpoints = []
    for row in result.all():
        ep = row[0]        # The Endpoint object
        count = row[1]     # The capture count
        endpoints.append(
            EndpointResponse(
                id=ep.id,
                slug=ep.slug,
                name=ep.name,
                is_active=ep.is_active,
                webhook_url=f"{settings.BACKEND_URL}/hook/{ep.slug}",
                capture_count=count,
                created_at=ep.created_at.isoformat(),
            )
        )
    return endpoints


@router.post("", response_model=EndpointResponse, status_code=201)
async def create_endpoint(
    req: CreateEndpointRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new webhook endpoint."""
    endpoint = Endpoint(
        name=req.name,
        user_id=user.id,
    )
    db.add(endpoint)
    await db.flush()

    return EndpointResponse(
        id=endpoint.id,
        slug=endpoint.slug,
        name=endpoint.name,
        is_active=endpoint.is_active,
        webhook_url=f"{settings.BACKEND_URL}/hook/{endpoint.slug}",
        capture_count=0,
        created_at=endpoint.created_at.isoformat(),
    )


@router.get("/{endpoint_id}", response_model=EndpointResponse)
async def get_endpoint(
    endpoint_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a single endpoint by ID."""
    result = await db.execute(
        select(
            Endpoint,
            func.count(Capture.id).label("capture_count"),
        )
        .outerjoin(Capture, Capture.endpoint_id == Endpoint.id)
        .where(Endpoint.id == endpoint_id, Endpoint.user_id == user.id)
        .group_by(Endpoint.id)
    )
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    ep = row[0]
    return EndpointResponse(
        id=ep.id,
        slug=ep.slug,
        name=ep.name,
        is_active=ep.is_active,
        webhook_url=f"{settings.BACKEND_URL}/hook/{ep.slug}",
        capture_count=row[1],
        created_at=ep.created_at.isoformat(),
    )


@router.patch("/{endpoint_id}", response_model=EndpointResponse)
async def update_endpoint(
    endpoint_id: str,
    req: UpdateEndpointRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an endpoint's name or active status."""
    result = await db.execute(
        select(Endpoint).where(
            Endpoint.id == endpoint_id,
            Endpoint.user_id == user.id,
        )
    )
    endpoint = result.scalar_one_or_none()

    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    if req.name is not None:
        endpoint.name = req.name
    if req.is_active is not None:
        endpoint.is_active = req.is_active

    await db.flush()

    # Get updated capture count
    count_result = await db.execute(
        select(func.count(Capture.id)).where(Capture.endpoint_id == endpoint.id)
    )
    count = count_result.scalar() or 0

    return EndpointResponse(
        id=endpoint.id,
        slug=endpoint.slug,
        name=endpoint.name,
        is_active=endpoint.is_active,
        webhook_url=f"{settings.BACKEND_URL}/hook/{endpoint.slug}",
        capture_count=count,
        created_at=endpoint.created_at.isoformat(),
    )


@router.delete("/{endpoint_id}", status_code=204)
async def delete_endpoint(
    endpoint_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an endpoint and all its captures."""
    result = await db.execute(
        select(Endpoint).where(
            Endpoint.id == endpoint_id,
            Endpoint.user_id == user.id,
        )
    )
    endpoint = result.scalar_one_or_none()

    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    await db.delete(endpoint)
