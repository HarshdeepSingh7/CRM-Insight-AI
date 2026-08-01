import uuid
from typing import Any, List
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import security
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.domain.security.entities import User
from app.schemas.auth import TokenPayload

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


async def get_current_user(
    db: AsyncSession = Depends(get_async_db), token: str = Depends(oauth2_scheme)
) -> User:
    """Dependency to retrieve the currently logged in user context using Unit of Work."""
    try:
        payload = security.decode_token(token)
        token_payload = TokenPayload(
            sub=payload.get("sub"),
            type=payload.get("type"),
            exp=payload.get("exp")
        )
        if token_payload.type != "access":
            raise AuthenticationError("Access token required.")
    except (JWTError, Exception):
        raise AuthenticationError("Invalid authentication token.")

    try:
        user_uuid = uuid.UUID(token_payload.sub)
    except ValueError:
        raise AuthenticationError("Malformed token identifier.")

    uow = SqlAlchemyUnitOfWork(db)
    user = await uow.users.get_by_uuid(record_uuid=user_uuid)
    if not user:
        raise AuthenticationError("User does not exist.")
        
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency checking user is flagged active."""
    if current_user.status != "active":
        raise AuthenticationError("User account is inactive.")
    return current_user


class RoleChecker:
    """Dependency check confirming user possesses sufficient role access rights."""
    
    def __init__(self, allowed_roles: List[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_active_user)) -> User:
        role_name = current_user.role.name if current_user.role else ""
        if role_name not in self.allowed_roles:
            raise PermissionDeniedError("You do not have access rights to perform this action.")
        return current_user


