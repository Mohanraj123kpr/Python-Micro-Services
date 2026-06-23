from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    PRODUCT_SERVICE_URL: str
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    OTLP_ENDPOINT: str = ""
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
