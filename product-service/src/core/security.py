from typing import Optional
from jose import JWTError, jwt
from src.config import settings


def decode_token(token: str) -> Optional[dict]:
    """Decode a JWT issued by user-service. Both services share the same SECRET_KEY."""
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
