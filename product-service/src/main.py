from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.database import engine, Base
from src.routers import products
from src.logging_config import configure_logging
from src.tracing import configure_tracing
from src.config import settings

configure_logging("product-service", settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_tracing("product-service", settings.OTLP_ENDPOINT)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Product Service",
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

app.include_router(products.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "product-service"}
