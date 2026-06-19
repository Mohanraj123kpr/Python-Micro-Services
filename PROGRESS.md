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

### product-service (port 8002)
- [x] FastAPI app with async SQLAlchemy + PostgreSQL (products_db)
- [x] JWT verification using shared SECRET_KEY (no user-service call on every request)
- [x] CRUD endpoints — create, list, get, update, delete
- [x] Category filter + pagination on list
- [x] Owner-based authorization (only creator can update/delete)
- [x] Dockerfile

### Infrastructure
- [x] docker-compose with shared postgres + redis
- [x] Multi-database init script (users_db + products_db)

---

## Todo

### order-service (port 8003)
- [x] Create order (calls product-service to validate + deduct stock)
- [x] List orders for a user
- [x] Get order by ID
- [x] Cancel order
- [x] Order statuses: pending → confirmed → shipped → delivered → cancelled
- [x] Inter-service HTTP call to product-service (httpx)
- [x] Price + name snapshot at order time (no cross-service FK)
- [x] orders_db

### payment-service (port 8004)
- [x] Initiate payment for an order
- [x] Mock payment gateway (90% success rate)
- [x] Payment statuses: pending → completed / failed / refunded
- [x] Saga pattern — confirms order on success, cancels on failure
- [x] Refund with compensating transaction (cancels order)
- [x] Duplicate payment prevention
- [x] payments_db

### notification-service (port 8005)
- [x] Send email/SMS notifications (mocked)
- [x] RabbitMQ consumer (fanout exchange "notifications")
- [x] Triggers: order_placed, payment_completed, payment_failed, order_shipped, order_cancelled
- [x] Notification log stored in notifications_db
- [x] GET /notifications — returns notification history for authenticated user
- [x] Consumer auto-reconnects with exponential backoff

### API Gateway (port 8000)
- [ ] Single entry point for all services
- [ ] Route requests to correct service
- [ ] Central JWT validation
- [ ] Rate limiting
- [ ] Options: hand-rolled FastAPI gateway or Nginx / Traefik

### Cross-cutting Concerns (after all services are built)
- [ ] Centralized structured logging (JSON logs)
- [ ] Distributed tracing (OpenTelemetry)
- [ ] Health check aggregation
- [ ] Service discovery basics
- [ ] Alembic migrations for each service (replace create_all)
- [ ] Environment-specific configs (dev/staging/prod)
