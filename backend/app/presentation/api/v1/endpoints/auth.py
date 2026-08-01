from datetime import timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Response, Cookie
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.shared.config.settings import settings
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import AuthenticationError
from app.schemas.base import ApiResponse
from app.schemas.auth import Token
from app.services.auth import auth_service

router = APIRouter()


@router.post("/login", response_model=ApiResponse[Token])
async def login(
    response: Response,
    db: AsyncSession = Depends(get_async_db),
    form_data: OAuth2PasswordRequestForm = Depends()
) -> ApiResponse[Token]:
    """Authenticates credentials, returning short-lived JWT access and long-lived HttpOnly refresh cookies."""
    user = await auth_service.authenticate(db, email=form_data.username, password=form_data.password)
    tokens = await auth_service.generate_tokens(user)
    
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
    db: AsyncSession = Depends(get_async_db),
    refresh_token: Optional[str] = Cookie(None)
) -> ApiResponse[Token]:
    """Issues new access and refresh tokens using refresh token cookies."""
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

    import uuid
    uow = SqlAlchemyUnitOfWork(db)
    user = await uow.users.get_by_uuid(record_uuid=uuid.UUID(subject))
    if not user:
        raise AuthenticationError("User session no longer exists.")
        
    new_tokens = await auth_service.generate_tokens(user)
    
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
    """Revokes session tokens and deletes active browser login cookies."""
    if refresh_token:
        try:
            payload = security.decode_token(refresh_token)
            subject = payload.get("sub")
            if subject:
                await auth_service.revoke_refresh_token(subject, settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400)
        except Exception:
            pass

    response.delete_cookie("refresh_token")
    return ApiResponse(
        success=True,
        data=None,
        message="User logged out and session revoked."
    )
