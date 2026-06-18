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
- [ ] Create order (calls product-service to validate + deduct stock)
- [ ] List orders for a user
- [ ] Get order by ID
- [ ] Cancel order
- [ ] Order statuses: pending → confirmed → shipped → delivered
- [ ] Inter-service HTTP call to product-service (httpx)
- [ ] orders_db

### payment-service (port 8004)
- [ ] Initiate payment for an order
- [ ] Mock payment processing (success/failure)
- [ ] Payment statuses: pending → completed → failed → refunded
- [ ] Notify order-service on payment result
- [ ] Introduces saga pattern (distributed transaction across services)
- [ ] payments_db

### notification-service (port 8005)
- [ ] Send email/SMS notifications (mocked)
- [ ] Consume events asynchronously (intro to message queues)
- [ ] Triggers: order placed, payment completed, order shipped
- [ ] Intro to RabbitMQ or Kafka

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
