"""
Reverse proxy helper.
Streams requests to a downstream service, preserving headers and body.
Injects X-User-Id and X-Request-Id for downstream services.
"""
import uuid
import logging
import httpx
from fastapi import Request, Response

logger = logging.getLogger(__name__)

# Hop-by-hop headers that must not be forwarded
_HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host",
}


async def proxy_request(
    request: Request,
    target_url: str,
    user_id: str | None = None,
) -> Response:
    """Forward the incoming request to target_url and return the response."""
    request_id = str(uuid.uuid4())

    # Build forwarded headers
    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in _HOP_BY_HOP
    }
    headers["x-request-id"] = request_id
    if user_id:
        headers["x-user-id"] = user_id

    body = await request.body()

    async with httpx.AsyncClient(timeout=30.0) as client:
        upstream = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            params=request.query_params,
        )

    logger.info(
        "proxied request",
        extra={
            "method": request.method,
            "path": str(request.url.path),
            "target": target_url,
            "status": upstream.status_code,
            "request_id": request_id,
        },
    )

    # Strip hop-by-hop from response too
    response_headers = {
        k: v for k, v in upstream.headers.items()
        if k.lower() not in _HOP_BY_HOP | {"content-encoding", "content-length"}
    }
    response_headers["x-request-id"] = request_id

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
        media_type=upstream.headers.get("content-type"),
    )
