from pydantic import BaseModel, EmailStr, Field

from app.core.security import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from app.shared.schemas import RequestModel


class RegisterRequest(RequestModel):
    email: EmailStr
    password: str = Field(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)


class RefreshRequest(RequestModel):
    refresh_token: str = Field(min_length=1, max_length=256)


class TokenPair(BaseModel):
    """Not wrapped in BaseResponse: OAuth2 clients expect these fields at the top level."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
