# E-Commerce Microservices Platform

A production-style e-commerce backend built with Python microservices. Covers the core patterns you'll encounter in real distributed systems — JWT auth, inter-service HTTP calls, async messaging, distributed tracing, and a saga for payment consistency.

## Architecture

```
Client
  └── API Gateway (8000)          ← JWT validation, rate limiting, routing
        ├── User Service (8001)   ← auth, profiles
        ├── Product Service (8002)← catalog, stock
        ├── Order Service (8003)  ← order lifecycle
        ├── Payment Service (8004)← payments, refunds, saga
        └── Notification Service (8005) ← event-driven notifications
```

**Infrastructure:** PostgreSQL · Redis · RabbitMQ · OpenTelemetry Collector

## Services

| Service | Port | Database | Description |
|---|---|---|---|
| api-gateway | 8000 | — | Single entry point, JWT auth, rate limiting, health aggregation |
| user-service | 8001 | users_db | Registration, login, JWT (access + refresh), Redis caching |
| product-service | 8002 | products_db | Product CRUD, category filter, stock management |
| order-service | 8003 | orders_db | Order lifecycle, inter-service calls to product-service |
| payment-service | 8004 | payments_db | Mock payments, saga pattern, refunds |
| notification-service | 8005 | notifications_db | RabbitMQ consumer, notification history |

## Tech Stack

- **Framework:** FastAPI + Uvicorn (async)
- **ORM:** SQLAlchemy 2.0 async + Alembic migrations
- **Database:** PostgreSQL 16 (one DB per service)
- **Cache:** Redis 7
- **Messaging:** RabbitMQ 3.13 (aio-pika)
- **Auth:** JWT via python-jose, bcrypt password hashing
- **Tracing:** OpenTelemetry SDK → OTLP Collector
- **Logging:** Structured JSON logs (python-json-logger)
- **Rate Limiting:** slowapi (60 req/min per IP, configurable)
- **HTTP client:** httpx (async inter-service calls)

## Communication Patterns

**Synchronous (HTTP)**
- Order Service → Product Service (validate & deduct stock)
- Payment Service → Order Service (confirm/cancel on payment result)

**Asynchronous (RabbitMQ fanout exchange `notifications`)**
- Order Service publishes: `order_placed`, `order_cancelled`, `order_shipped`
- Payment Service publishes: `payment_completed`, `payment_failed`
- Notification Service consumes all events

## Quick Start

**Prerequisites:** Docker + Docker Compose

```bash
git clone <repo-url>
cd <repo>
docker compose up --build
```

All services start automatically with health checks ensuring proper startup order.

**Ports exposed:**

| Service | URL |
|---|---|
| API Gateway | http://localhost:8000 |
| RabbitMQ Management | http://localhost:15673 |
| OTLP gRPC | localhost:4317 |
| OTLP HTTP | localhost:4318 |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6380 |

## API Overview

All requests go through the API Gateway at `http://localhost:8000`.

**Public routes (no auth)**

```
POST /v1/auth/register
POST /v1/auth/login
POST /v1/auth/refresh
GET  /products
GET  /products/{id}
```

**Protected routes (Bearer token required)**

```
GET/PATCH       /v1/users/me
POST            /products
PATCH/DELETE    /products/{id}
GET/POST        /orders
POST            /orders/{id}/cancel
PATCH           /orders/{id}/status
GET/POST        /payments
POST            /payments/{id}/refund
GET             /notifications
GET             /health
```

### Auth flow

```bash
# Register
curl -X POST http://localhost:8000/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123", "full_name": "Test User"}'

# Login → returns access_token + refresh_token
curl -X POST http://localhost:8000/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'

# Use token
curl http://localhost:8000/orders \
  -H "Authorization: Bearer <access_token>"
```

## Environment Variables

Each service reads from its `.env` file. Copy the `.env.example` in each service directory and adjust.

**Shared across services**

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | JWT signing key — change in production |
| `ALGORITHM` | `HS256` |
| `LOG_LEVEL` | `INFO` / `DEBUG` |
| `OTLP_ENDPOINT` | OpenTelemetry collector endpoint |

**Service-specific**

| Service | Variable | Default |
|---|---|---|
| user-service | `REDIS_URL` | `redis://redis:6379` |
| user-service | `ACCESS_TOKEN_EXPIRE_MINUTES` | `15` |
| user-service | `REFRESH_TOKEN_EXPIRE_DAYS` | `7` |
| order-service | `PRODUCT_SERVICE_URL` | `http://product-service:8002` |
| payment-service | `ORDER_SERVICE_URL` | `http://order-service:8003` |
| notification-service | `RABBITMQ_URL` | `amqp://guest:guest@rabbitmq:5672/` |
| api-gateway | `RATE_LIMIT` | `60/minute` |

## Database Migrations

Each service has its own Alembic setup. Run migrations per service:

```bash
cd <service-name>

# Generate migration
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/<db_name> \
  alembic revision --autogenerate -m "initial"

# Apply
alembic upgrade head
```

Database names: `users_db`, `products_db`, `orders_db`, `payments_db`, `notifications_db`

## Observability

**Distributed Tracing**

All services instrument with OpenTelemetry and export traces via OTLP gRPC to the collector at port `4317`. To visualise traces, add Jaeger to `docker-compose.yml`:

```yaml
jaeger:
  image: jaegertracing/all-in-one:1.60
  ports:
    - "16686:16686"   # UI
    - "14317:4317"    # OTLP gRPC (avoid collision with collector)
```

Then update `otel-collector-config.yml` to forward to Jaeger.

**Structured Logging**

All services emit JSON logs. Feed them into any log aggregation stack (ELK, Loki, CloudWatch).

**Health Check**

```bash
curl http://localhost:8000/health
```

Returns aggregated status of all 5 downstream services.

## Notable Design Decisions

- **Saga pattern** — payment-service confirms the order on success or cancels it on failure/refund, keeping consistency without distributed transactions
- **Price snapshots** — orders store product name + price at creation time, no cross-service foreign keys
- **Centralised JWT validation** — the gateway validates tokens for all protected routes; services still verify the `X-User-Id` header for ownership checks
- **Per-service databases** — each service owns its schema and migrates independently
- **Exponential backoff** — notification-service consumer reconnects automatically on RabbitMQ failure

## Project Structure

```
.
├── api-gateway/
├── user-service/
├── product-service/
├── order-service/
├── payment-service/
├── notification-service/
├── docker-compose.yml
├── otel-collector-config.yml
├── init-db.sh                  # creates all 5 databases on first run
└── ecommerce-platform.postman_collection.json
```

Each service follows the same layout:

```
<service>/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   ├── routers/
│   ├── core/          # auth dependencies
│   ├── tracing.py
│   └── logging_config.py
├── alembic/
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Postman Collection

Import `ecommerce-platform.postman_collection.json` for a ready-made set of requests covering all endpoints.
