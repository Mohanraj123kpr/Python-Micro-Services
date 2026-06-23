# Microservices Learning Project — E-Commerce Platform

## Completed

### user-service (port 8001)
- [x] FastAPI app with async SQLAlchemy + PostgreSQL
- [x] JWT auth (access + refresh tokens)
- [x] Password hashing with bcrypt
- [x] Register, login, refresh token endpoints
- [x] Get/update user profile
- [x] Redis integration
- [x] Dockerfile
- [x] Alembic migrations
- [x] Structured JSON logging
- [x] OpenTelemetry tracing

### product-service (port 8002)
- [x] FastAPI app with async SQLAlchemy + PostgreSQL (products_db)
- [x] JWT verification using shared SECRET_KEY (no user-service call on every request)
- [x] CRUD endpoints — create, list, get, update, delete
- [x] Category filter + pagination on list
- [x] Owner-based authorization (only creator can update/delete)
- [x] Dockerfile
- [x] Alembic migrations
- [x] Structured JSON logging
- [x] OpenTelemetry tracing

### order-service (port 8003)
- [x] Create order (calls product-service to validate + deduct stock)
- [x] List orders for a user
- [x] Get order by ID
- [x] Cancel order
- [x] Order statuses: pending → confirmed → shipped → delivered → cancelled
- [x] Inter-service HTTP call to product-service (httpx)
- [x] Price + name snapshot at order time (no cross-service FK)
- [x] orders_db
- [x] Alembic migrations
- [x] Structured JSON logging
- [x] OpenTelemetry tracing

### payment-service (port 8004)
- [x] Initiate payment for an order
- [x] Mock payment gateway (90% success rate)
- [x] Payment statuses: pending → completed / failed / refunded
- [x] Saga pattern — confirms order on success, cancels on failure
- [x] Refund with compensating transaction (cancels order)
- [x] Duplicate payment prevention
- [x] payments_db
- [x] Alembic migrations
- [x] Structured JSON logging
- [x] OpenTelemetry tracing

### notification-service (port 8005)
- [x] Send email/SMS notifications (mocked)
- [x] RabbitMQ consumer (fanout exchange "notifications")
- [x] Triggers: order_placed, payment_completed, payment_failed, order_shipped, order_cancelled
- [x] Notification log stored in notifications_db
- [x] GET /notifications — returns notification history for authenticated user
- [x] Consumer auto-reconnects with exponential backoff
- [x] Alembic migrations
- [x] Structured JSON logging
- [x] OpenTelemetry tracing

### API Gateway (port 8000)
- [x] Single entry point for all services
- [x] Route requests to correct service
- [x] Central JWT validation (access tokens, public routes exempt)
- [x] Rate limiting (slowapi, 60 req/min per IP, configurable)
- [x] Health check aggregation — polls all 5 services
- [x] Structured JSON logging
- [x] OpenTelemetry tracing
- [x] Dockerfile

### Cross-cutting Concerns
- [x] Centralized structured logging (JSON logs via python-json-logger, all services)
- [x] Distributed tracing (OpenTelemetry SDK + OTLP export to otel-collector)
- [x] Health check aggregation (GET /health on gateway aggregates all services)
- [x] Alembic migrations for each service (replaces create_all)
- [x] otel-collector-config.yml (debug exporter, Prometheus metrics endpoint)
- [x] docker-compose updated with api-gateway + otel-collector services

### Infrastructure
- [x] docker-compose with shared postgres + redis + rabbitmq
- [x] Multi-database init script (users_db + products_db + orders_db + payments_db + notifications_db)

---

## Notes

### Running migrations (per service)
```bash
cd <service>
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/<db> \
  alembic revision --autogenerate -m "initial"
alembic upgrade head
```

### Adding Jaeger UI for traces
Uncomment the `otlp/jaeger` exporter in `otel-collector-config.yml` and add to docker-compose:
```yaml
jaeger:
  image: jaegertracing/all-in-one:1.60
  ports:
    - "16686:16686"  # UI
    - "4317:4317"    # OTLP gRPC (use different port if collector is present)
```

### Environment configs (dev/staging/prod)
Each service reads from `.env` via pydantic-settings. Override per environment by
mounting a different `.env` file or injecting env vars at the container level.
The `LOG_LEVEL` and `OTLP_ENDPOINT` vars are the main knobs to adjust per environment.
