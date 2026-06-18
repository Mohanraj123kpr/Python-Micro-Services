from pydantic import BaseModel
from typing import Optional


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str          # user id
    type: str         # "access" or "refresh"
    exp: Optional[int] = None


class RefreshRequest(BaseModel):
    refresh_token: str
