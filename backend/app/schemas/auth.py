from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Payload representing login credential checks."""
    email: EmailStr = Field(..., description="Target verified user email.")
    password: str = Field(..., min_length=8, description="Standard secure account credentials.")


class Token(BaseModel):
    """Structure wrapping validated authentication response pairs."""
    access_token: str = Field(..., description="Short-lived Access Token.")
    refresh_token: str = Field(..., description="Long-lived HttpOnly Refresh Token representation.")
    token_type: str = Field(default="bearer", description="Token schema designation.")


class TokenPayload(BaseModel):
    """Decoded JWT payload verification structure."""
    sub: str = Field(..., description="Subject claim representing unique User ID.")
    type: str = Field(..., description="Declares token categorization (access or refresh).")
    exp: int = Field(..., description="Expiry epoch time indicator.")
