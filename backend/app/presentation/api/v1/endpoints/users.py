import uuid
from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user, RoleChecker
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.user import UserCreate, UserResponse
from app.application.users.commands.create_user import CreateUserCommand, CreateUserCommandHandler

router = APIRouter()

# Role guards
require_admin = RoleChecker(allowed_roles=["Administrator"])


@router.post("", response_model=ApiResponse[UserResponse], status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_admin)
) -> ApiResponse[UserResponse]:
    """Registers a new system user profile. (Admin access only)"""
    uow = SqlAlchemyUnitOfWork(db)
    command = CreateUserCommand(
        email=payload.email,
        password=payload.password,
        full_name=payload.full_name,
        phone_number=payload.phone_number,
        role_id=payload.role_id
    )
    
    handler = CreateUserCommandHandler(uow)
    user = await handler.handle(command)
    
    return ApiResponse(
        success=True,
        data=UserResponse.model_validate(user),
        message="Created new user record successfully."
    )


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_current_user_profile(
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[UserResponse]:
    """Fetch details of the currently active user session."""
    return ApiResponse(
        success=True,
        data=UserResponse.model_validate(current_user),
        message="Fetched active profile context successfully."
    )


@router.get("/{user_uuid}", response_model=ApiResponse[UserResponse])
async def get_user_by_uuid(
    user_uuid: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_admin)
) -> ApiResponse[UserResponse]:
    """Retrieve details of a user profile by its UUID. (Admin access only)"""
    uow = SqlAlchemyUnitOfWork(db)
    user = await uow.users.get_by_uuid(record_uuid=user_uuid)
    if not user:
        raise NotFoundError(resource_name="User", identifier=user_uuid)
        
    return ApiResponse(
        success=True,
        data=UserResponse.model_validate(user),
        message="Fetched user record."
    )


@router.get("", response_model=ApiResponse[List[UserResponse]])
async def list_users(
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[UserResponse]]:
    """Retrieve all users in the system."""
    uow = SqlAlchemyUnitOfWork(db)
    # Get all users by direct select or repo list
    from sqlalchemy import select
    from app.domain.security.entities import User
    stmt = select(User)
    result = await db.execute(stmt)
    users = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[UserResponse.model_validate(u) for u in users],
        message="Fetched system users successfully."
    )

