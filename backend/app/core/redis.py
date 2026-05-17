"""
Redis connection for Pub/Sub.

HOW PUB/SUB WORKS:
- When a webhook arrives, we PUBLISH a message to a Redis channel
- SSE connections SUBSCRIBE to that channel
- Redis instantly pushes the message to all subscribers
- This is how the dashboard updates in real-time without polling

Think of it like a radio station:
- Publishing = broadcasting a message
- Subscribing = tuning into the station
- The channel name = the radio frequency
"""

import redis.asyncio as aioredis
from app.core.config import settings

# Create a Redis connection pool (reuses connections efficiently)
redis_pool = aioredis.ConnectionPool.from_url(
    settings.REDIS_URL,
    max_connections=50,
    decode_responses=True,  # Return strings instead of bytes
)


def get_redis() -> aioredis.Redis:
    """Get a Redis client from the pool."""
    return aioredis.Redis(connection_pool=redis_pool)


async def publish_capture(endpoint_id: str, capture_data: str):
    """
    Publish a new capture event to Redis.
    All SSE clients listening on this endpoint's channel will receive it.
    
    Args:
        endpoint_id: The endpoint UUID (used as channel name)
        capture_data: JSON string of the captured request
    """
    r = get_redis()
    # Channel name format: "captures:{endpoint_id}"
    channel = f"captures:{endpoint_id}"
    await r.publish(channel, capture_data)


async def subscribe_captures(endpoint_id: str):
    """
    Subscribe to capture events for a specific endpoint.
    Returns an async generator that yields messages as they arrive.
    
    Used by the SSE router to stream events to the frontend.
    """
    r = get_redis()
    pubsub = r.pubsub()
    channel = f"captures:{endpoint_id}"
    await pubsub.subscribe(channel)

    try:
        async for message in pubsub.listen():
            # Redis sends different message types:
            # "subscribe" = confirmation we subscribed
            # "message" = actual data
            if message["type"] == "message":
                yield message["data"]
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.close()
