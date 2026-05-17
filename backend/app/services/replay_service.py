"""
Replay service — re-sends a captured webhook to a target URL.

WHY THIS IS USEFUL:
When debugging webhooks, you often need to:
1. Capture a webhook from Stripe/GitHub
2. Fix a bug in your handler
3. Re-send the EXACT same webhook to test the fix

Without replay, you'd have to trigger the event again from the source
(like making another payment on Stripe). Replay saves massive time.
"""

import httpx
from app.models.capture import Capture


async def replay_request(capture: Capture, target_url: str) -> dict:
    """
    Replay a captured request to a target URL.
    
    Args:
        capture: The original captured request
        target_url: Where to send it (e.g. http://localhost:5000/my-handler)
    
    Returns:
        Dictionary with the response status, headers, and body
    """
    # Filter out headers that shouldn't be forwarded
    # (these are specific to the original request and would cause issues)
    skip_headers = {
        "host", "content-length", "transfer-encoding",
        "connection", "keep-alive",
    }
    
    forwarded_headers = {
        k: v for k, v in (capture.headers or {}).items()
        if k.lower() not in skip_headers
    }

    # Add a custom header so the receiver knows this is a replay
    forwarded_headers["X-HookSpy-Replay"] = "true"
    forwarded_headers["X-HookSpy-Original-Id"] = capture.id

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=capture.method,
                url=target_url,
                headers=forwarded_headers,
                json=capture.body if capture.body else None,
                params=capture.query_params if capture.query_params else None,
            )

            # Try to parse response as JSON, fall back to text
            try:
                response_body = response.json()
            except Exception:
                response_body = response.text

            return {
                "success": True,
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "body": response_body,
                "elapsed_ms": response.elapsed.total_seconds() * 1000,
            }

    except httpx.TimeoutException:
        return {
            "success": False,
            "error": "Request timed out after 30 seconds",
        }
    except httpx.RequestError as e:
        return {
            "success": False,
            "error": f"Connection failed: {str(e)}",
        }
