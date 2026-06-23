import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.database import engine, Base
from src.routers import notifications
from src.messaging.consumer import start_consumer
from src.logging_config import configure_logging
from src.tracing import configure_tracing
from src.config import settings

configure_logging("notification-service", settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_tracing("notification-service", settings.OTLP_ENDPOINT)
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Start RabbitMQ consumer as a background task
    consumer_task = asyncio.create_task(start_consumer())

    yield

    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        pass

    await engine.dispose()


app = FastAPI(
    title="Notification Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(notifications.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "notification-service"}
