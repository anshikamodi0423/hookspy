"""
Replay router — re-send a captured webhook to any URL.

ENDPOINT:
  POST /api/replay/{capture_id}
  Body: { "target_url": "https://my-server.com/webhook-handler" }

This takes a previously captured request and sends it to a new URL,
preserving the original method, headers, and body.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, HttpUrl
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.capture import Capture
from app.models.endpoint import Endpoint
from app.services.replay_service import replay_request

router = APIRouter(prefix="/api/replay", tags=["replay"])


class ReplayRequest(BaseModel):
    target_url: str  # Where to send the replayed request


@router.post("/{capture_id}")
async def replay_capture(
    capture_id: str,
    req: ReplayRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Replay a captured webhook request to a target URL.
    
    Only the owner of the endpoint can replay its captures.
    """
    # Find the capture
    result = await db.execute(
        select(Capture).where(Capture.id == capture_id)
    )
    capture = result.scalar_one_or_none()

    if not capture:
        raise HTTPException(status_code=404, detail="Capture not found")

    # Verify ownership — the capture belongs to an endpoint owned by this user
    ep_result = await db.execute(
        select(Endpoint).where(
            Endpoint.id == capture.endpoint_id,
            Endpoint.user_id == user.id,
        )
    )
    if not ep_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Capture not found")

    # Replay it
    result = await replay_request(capture, req.target_url)
    return result
