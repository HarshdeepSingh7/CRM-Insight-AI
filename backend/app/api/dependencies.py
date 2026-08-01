import uuid
from typing import List
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core import security
from app.core.database import get_db
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.repositories.user import user_repository
from app.domain.security.entities import User
from app.schemas.auth import TokenPayload

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)


async def get_current_user(
    db: AsyncSession = Depends(get_db), token: str = Depends(oauth2_scheme)
) -> User:
    """Dependency to extract the current authenticated user from JWT token."""
    try:
        payload = security.decode_token(token)
        token_data = TokenPayload(
            sub=payload.get("sub"),
            type=payload.get("type"),
            exp=payload.get("exp")
        )
        if token_data.type != "access":
            raise AuthenticationError("Invalid token type. Access token required.")
    except (JWTError, Exception) as e:
        raise AuthenticationError("Could not validate credentials.")

    try:
        user_uuid = uuid.UUID(token_data.sub)
    except ValueError:
        raise AuthenticationError("Invalid user identification key format.")

    user = await user_repository.get_by_uuid(db, record_uuid=user_uuid)
    if not user:
        raise AuthenticationError("User associated with this token does not exist.")
        
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency that checks if the current user is active."""
    if current_user.status != "active":
        raise AuthenticationError("User account is inactive.")
    return current_user


class RoleChecker:
    """Dependency check confirming user possesses sufficient role access rights."""
    
    def __init__(self, allowed_roles: List[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_active_user)) -> User:
        # Resolve user role relation
        role_name = current_user.role.name if current_user.role else ""
        if role_name not in self.allowed_roles:
            raise PermissionDeniedError("You do not have access rights to perform this action.")
        return current_user
