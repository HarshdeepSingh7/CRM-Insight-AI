from typing import Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user, RoleChecker
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.support import HealthResponse
from app.application.support.commands import UpdateHealthScoreCommand, UpdateHealthScoreCommandHandler

router = APIRouter()

# Reusable role guards
require_success_role = RoleChecker(allowed_roles=["Administrator", "Sales Representative", "Marketing Manager"])


@router.post("/health", response_model=ApiResponse[HealthResponse], status_code=status.HTTP_200_OK)
async def update_customer_health_profile(
    payload: UpdateHealthScoreCommand,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_success_role)
) -> ApiResponse[HealthResponse]:
    """Logs or updates target customer health score and engagement ratings."""
    payload.tenant_id = tenant_id
    uow = SqlAlchemyUnitOfWork(db)
    handler = UpdateHealthScoreCommandHandler(uow)
    health = await handler.handle(payload)

    return ApiResponse(
        success=True,
        data=HealthResponse.model_validate(health),
        message="Customer success health profile updated successfully."
    )


@router.get("/health/{customer_id}", response_model=ApiResponse[HealthResponse])
async def get_customer_health_profile(
    customer_id: int,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_success_role)
) -> ApiResponse[HealthResponse]:
    """Fetch health score and engagement rating for a customer profile by ID."""
    uow = SqlAlchemyUnitOfWork(db)
    health = await uow.customer_health.get_by_customer_id(tenant_id=tenant_id, customer_id=customer_id)
    if not health:
        raise NotFoundError(resource_name="CustomerSuccessHealth", identifier=customer_id)

    return ApiResponse(
        success=True,
        data=HealthResponse.model_validate(health),
        message="Fetched customer success health profile."
    )
