"""
Capture service — business logic for processing incoming webhooks.

Separating business logic from routes is a good practice because:
1. Routes handle HTTP concerns (parsing requests, sending responses)
2. Services handle business logic (saving data, publishing events)
3. This makes testing easier — you can test the service without HTTP
"""

import json
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.capture import Capture
from app.core.redis import publish_capture


async def create_capture(
    db: AsyncSession,
    endpoint_id: str,
    method: str,
    headers: dict,
    body: dict | None,
    query_params: dict | None,
    source_ip: str | None,
    content_length: int,
    content_type: str | None,
) -> Capture:
    """
    Save a captured webhook request to the database
    AND publish it to Redis so SSE clients get it in real-time.
    """
    # 1. Create the Capture record
    capture = Capture(
        endpoint_id=endpoint_id,
        method=method,
        headers=headers,
        body=body or {},
        query_params=query_params or {},
        source_ip=source_ip,
        content_length=content_length,
        content_type=content_type,
        received_at=datetime.now(timezone.utc),
    )

    # 2. Save to PostgreSQL
    db.add(capture)
    await db.flush()  # flush() assigns the ID without committing the transaction

    # 3. Publish to Redis for real-time SSE streaming
    # We serialize the capture to JSON and publish it
    capture_json = json.dumps(capture.to_dict(), default=str)
    await publish_capture(endpoint_id, capture_json)

    return capture
