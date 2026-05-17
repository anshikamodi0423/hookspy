"""
SSE (Server-Sent Events) router — real-time streaming to the frontend.

ENDPOINT:
  GET /api/stream/{endpoint_id}  (requires JWT as query param)

HOW SSE WORKS (vs WebSocket):
┌──────────────────────────────────────────────────────────────┐
│  SSE (Server-Sent Events)     vs    WebSocket                │
│  ─────────────────────────    ──    ─────────────────────── │
│  One-directional (server→client)    Bi-directional           │
│  Works over regular HTTP            Separate protocol (ws://) │
│  Auto-reconnects if disconnected    Manual reconnect needed   │
│  Simpler to implement               More complex              │
│  Perfect for: live feeds, notifications, dashboards           │
│  Use WebSocket when: chat, games, collaborative editing       │
└──────────────────────────────────────────────────────────────┘

For our use case (server pushes new captures to the dashboard),
SSE is actually BETTER than WebSocket because:
1. The client never needs to send data through this connection
2. SSE auto-reconnects — if the user's WiFi drops, it resumes
3. It's just HTTP — no special proxy configuration needed

The flow:
1. Frontend opens an SSE connection: new EventSource("/api/stream/abc")
2. Backend subscribes to Redis pub/sub for that endpoint
3. When a webhook arrives → saved to DB → published to Redis → SSE pushes to browser
4. Frontend receives the event and adds it to the capture list
"""

import asyncio
from fastapi import APIRouter, HTTPException, Query
from sse_starlette.sse import EventSourceResponse
from sqlalchemy import select

from app.core.security import decode_access_token
from app.core.redis import subscribe_captures
from app.core.database import async_session
from app.models.endpoint import Endpoint

router = APIRouter(tags=["stream"])


@router.get("/api/stream/{endpoint_id}")
async def stream_captures(
    endpoint_id: str,
    token: str = Query(..., description="JWT access token"),
):
    """
    Stream new captures in real-time via Server-Sent Events.
    
    NOTE: SSE doesn't support custom headers (like Authorization: Bearer xxx).
    So we pass the JWT token as a query parameter instead:
        /api/stream/abc123?token=eyJhbG...
    
    This is a common pattern — even Stripe does this for their webhooks dashboard.
    """
    # Validate the token
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Verify the endpoint belongs to this user
    async with async_session() as db:
        result = await db.execute(
            select(Endpoint).where(
                Endpoint.id == endpoint_id,
                Endpoint.user_id == user_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Endpoint not found")

    # Create the SSE event generator
    async def event_generator():
        """
        Yields SSE events as they come from Redis.
        Each event is a JSON string containing the capture data.
        """
        try:
            async for capture_data in subscribe_captures(endpoint_id):
                # SSE format: each event has a "data" field
                # The frontend's EventSource API parses this automatically
                yield {
                    "event": "new_capture",
                    "data": capture_data,
                }
        except asyncio.CancelledError:
            # Client disconnected — this is normal
            pass

    # Return the SSE response
    # EventSourceResponse keeps the HTTP connection open and streams events
    return EventSourceResponse(
        event_generator(),
        media_type="text/event-stream",
    )
