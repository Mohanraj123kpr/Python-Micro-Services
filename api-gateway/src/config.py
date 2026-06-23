from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str
    ALGORITHM: str = "HS256"

    USER_SERVICE_URL: str = "http://user-service:8001"
    PRODUCT_SERVICE_URL: str = "http://product-service:8002"
    ORDER_SERVICE_URL: str = "http://order-service:8003"
    PAYMENT_SERVICE_URL: str = "http://payment-service:8004"
    NOTIFICATION_SERVICE_URL: str = "http://notification-service:8005"

    # Rate limiting (requests per minute per IP)
    RATE_LIMIT: str = "60/minute"

    OTLP_ENDPOINT: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
