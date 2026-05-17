"""
Webhook catch-all router — the heart of HookSpy.

This is the route that external services (Stripe, GitHub, etc.) hit.
It accepts ANY HTTP method on /hook/{slug} and captures everything.

KEY CONCEPT: CATCH-ALL ROUTE
Most routes handle one specific method (GET, POST, etc.).
This route handles ALL methods on a single path. That's unusual
and impressive — it means we capture webhooks regardless of how
the sender configured them.

NO AUTHENTICATION on this route — external services don't have our JWT.
The slug itself acts as a "secret" (it's random and hard to guess).
"""

import json
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.endpoint import Endpoint
from app.services.capture_service import create_capture

router = APIRouter(tags=["webhook"])


# api_route with multiple methods = catch-all for any HTTP method
@router.api_route(
    "/hook/{slug}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"],
)
async def receive_webhook(
    slug: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Capture any incoming HTTP request to this endpoint.
    
    This route does three things:
    1. Find the endpoint by slug
    2. Extract all request data (method, headers, body, query params, IP)
    3. Save it via capture_service (which also publishes to Redis)
    """
    # 1. Find the endpoint
    result = await db.execute(
        select(Endpoint).where(Endpoint.slug == slug)
    )
    endpoint = result.scalar_one_or_none()

    # If endpoint doesn't exist or is deactivated, return 404
    if not endpoint:
        return JSONResponse(
            status_code=404,
            content={"error": "Endpoint not found"},
        )

    if not endpoint.is_active:
        return JSONResponse(
            status_code=410,  # 410 Gone — endpoint exists but is disabled
            content={"error": "Endpoint is deactivated"},
        )

    # 2. Extract request data

    # Headers — convert to a plain dict
    # request.headers is a special object; we need a regular dict for JSONB
    headers_dict = dict(request.headers)

    # Body — try to parse as JSON, fall back to raw text
    body = None
    try:
        body = await request.json()
    except Exception:
        # Not JSON — could be form data, XML, plain text, or empty
        raw_body = await request.body()
        if raw_body:
            try:
                body = {"_raw": raw_body.decode("utf-8")}
            except UnicodeDecodeError:
                body = {"_raw": "[binary data]", "_size": len(raw_body)}

    # Query parameters — ?key=value&key2=value2
    query_params = dict(request.query_params) if request.query_params else {}

    # Client IP address
    source_ip = request.client.host if request.client else None

    # Content length
    content_length = int(headers_dict.get("content-length", 0))
    content_type = headers_dict.get("content-type")

    # 3. Save the capture
    capture = await create_capture(
        db=db,
        endpoint_id=endpoint.id,
        method=request.method,
        headers=headers_dict,
        body=body,
        query_params=query_params,
        source_ip=source_ip,
        content_length=content_length,
        content_type=content_type,
    )

    # Return 200 OK — the external service needs to know we received it
    return JSONResponse(
        status_code=200,
        content={
            "received": True,
            "capture_id": capture.id,
        },
    )
