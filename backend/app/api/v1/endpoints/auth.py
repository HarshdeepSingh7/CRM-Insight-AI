from datetime import timedelta
from fastapi import APIRouter, Depends, Response, Cookie
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AuthenticationError
from app.schemas.base import ApiResponse
from app.schemas.auth import Token, LoginRequest
from app.services.auth import auth_service

router = APIRouter()


@router.post("/login", response_model=ApiResponse[Token])
async def login(
    response: Response,
    db: AsyncSession = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> ApiResponse[Token]:
    """Authenticates username (email) and password, setting HttpOnly refresh cookies."""
    user = await auth_service.authenticate(db, email=form_data.username, password=form_data.password)
    tokens = await auth_service.generate_tokens(user)
    
    # Set HttpOnly refresh cookie for client storage compliance
    response.set_cookie(
        key="refresh_token",
        value=tokens.refresh_token,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        secure=True,
        samesite="strict"
    )
    
    return ApiResponse(
        success=True,
        data=tokens,
        message="User authentication successful."
    )


@router.post("/refresh", response_model=ApiResponse[Token])
async def refresh(
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh_token: Optional[str] = Cookie(None)
) -> ApiResponse[Token]:
    """Reads refresh cookie and issues a new access token if session is valid."""
    if not refresh_token:
        raise AuthenticationError("Refresh session token missing.")
        
    try:
        payload = security.decode_token(refresh_token)
        token_type = payload.get("type")
        subject = payload.get("sub")
        if token_type != "refresh" or not subject:
            raise AuthenticationError("Invalid session token payload.")
    except Exception:
        raise AuthenticationError("Session token expired or corrupted.")

    is_revoked = await auth_service.is_refresh_token_revoked(subject)
    if is_revoked:
        raise AuthenticationError("Session has been explicitly terminated.")

    # Generate fresh tokens
    import uuid
    from app.repositories.user import user_repository
    user = await user_repository.get_by_uuid(db, record_uuid=uuid.UUID(subject))
    if not user:
        raise AuthenticationError("User session no longer exists.")
        
    new_tokens = await auth_service.generate_tokens(user)
    
    # Update cookie
    response.set_cookie(
        key="refresh_token",
        value=new_tokens.refresh_token,
        httponly=True,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        secure=True,
        samesite="strict"
    )

    return ApiResponse(
        success=True,
        data=new_tokens,
        message="Session tokens successfully refreshed."
    )


@router.post("/logout", response_model=ApiResponse[None])
async def logout(
    response: Response,
    refresh_token: Optional[str] = Cookie(None)
) -> ApiResponse[None]:
    """Revokes current session tokens and clears authentication cookies."""
    if refresh_token:
        try:
            payload = security.decode_token(refresh_token)
            subject = payload.get("sub")
            if subject:
                # Blacklist the refresh token for security
                await auth_service.revoke_refresh_token(subject, settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400)
        except Exception:
            pass  # Fail silent if token is already expired/corrupted

    response.delete_cookie("refresh_token")
    return ApiResponse(
        success=True,
        data=None,
        message="User logged out and session revoked."
    )
from typing import Optional
