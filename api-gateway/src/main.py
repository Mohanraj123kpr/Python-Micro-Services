"""
API Gateway — single entry point for all downstream microservices.

Responsibilities:
  - Central JWT validation (access tokens only)
  - Request routing to correct service
  - Rate limiting (slowapi, per-IP)
  - Health check aggregation (/health)
  - Structured JSON logging
  - OpenTelemetry tracing
"""
import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from src.config import settings
from src.logging_config import configure_logging
from src.tracing import configure_tracing
from src.security import decode_token
from src.routes import ROUTES
from src.proxy import proxy_request

configure_logging("api-gateway")
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_tracing("api-gateway", settings.OTLP_ENDPOINT)
    logger.info("API Gateway starting up")
    yield
    logger.info("API Gateway shutting down")


app = FastAPI(
    title="API Gateway",
    version="1.0.0",
    description="Central entry point — routes, authenticates, and rate-limits all service requests",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Health check aggregation
# ---------------------------------------------------------------------------

_SERVICES = {
    "user-service":         settings.USER_SERVICE_URL,
    "product-service":      settings.PRODUCT_SERVICE_URL,
    "order-service":        settings.ORDER_SERVICE_URL,
    "payment-service":      settings.PAYMENT_SERVICE_URL,
    "notification-service": settings.NOTIFICATION_SERVICE_URL,
}


async def _check_service(name: str, base_url: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{base_url}/health")
        return {"status": "ok" if r.status_code == 200 else "degraded", "code": r.status_code}
    except Exception as exc:
        return {"status": "unreachable", "error": str(exc)}


@app.get("/health")
@limiter.exempt
async def health():
    import asyncio
    results = await asyncio.gather(
        *[_check_service(name, url) for name, url in _SERVICES.items()]
    )
    services = dict(zip(_SERVICES.keys(), results))
    overall = "ok" if all(s["status"] == "ok" for s in services.values()) else "degraded"
    return {"status": overall, "gateway": "ok", "services": services}


# ---------------------------------------------------------------------------
# Main catch-all proxy router
# ---------------------------------------------------------------------------

@app.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
)
@limiter.limit(settings.RATE_LIMIT)
async def gateway(request: Request, full_path: str):
    path = "/" + full_path

    # Match against route table
    matched = next(
        (r for r in ROUTES if path == r.prefix or path.startswith(r.prefix + "/")),
        None,
    )

    if matched is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No route for this path")

    user_id: str | None = None

    if not matched.public:
        # Validate JWT
        auth = request.headers.get("authorization", "")
        if not auth.lower().startswith("bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid Authorization header",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = auth.split(" ", 1)[1]
        payload = decode_token(token)
        if not payload or payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user_id = payload["sub"]

    target_url = matched.upstream + path
    return await proxy_request(request, target_url, user_id)
