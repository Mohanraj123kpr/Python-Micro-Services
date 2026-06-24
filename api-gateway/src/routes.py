"""
Route table — maps gateway path prefixes to downstream service URLs.

Public routes skip JWT validation.
Protected routes extract user_id from the token and forward X-User-Id.
"""
from dataclasses import dataclass
from src.config import settings


@dataclass
class Route:
    prefix: str           # gateway path prefix (without trailing slash)
    upstream: str         # downstream base URL
    public: bool = False  # True → no JWT required


ROUTES: list[Route] = [
    # Public auth endpoints
    Route(prefix="/v1/auth",       upstream=settings.USER_SERVICE_URL,        public=True),
    # Protected service routes
    Route(prefix="/v1/users",      upstream=settings.USER_SERVICE_URL),
    Route(prefix="/products",      upstream=settings.PRODUCT_SERVICE_URL),
    Route(prefix="/orders",        upstream=settings.ORDER_SERVICE_URL),
    Route(prefix="/payments",      upstream=settings.PAYMENT_SERVICE_URL),
    Route(prefix="/notifications", upstream=settings.NOTIFICATION_SERVICE_URL),
]
