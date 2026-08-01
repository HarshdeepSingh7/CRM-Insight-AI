import uuid
from typing import Any, List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.sales import DealCreate, DealResponse
from app.application.sales.commands import (
    TransitionDealStageCommand,
    TransitionDealStageCommandHandler
)
from app.domain.sales.entities import Deal

router = APIRouter()


@router.post("", response_model=ApiResponse[DealResponse], status_code=status.HTTP_201_CREATED)
async def create_deal(
    payload: DealCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[DealResponse]:
    """Create a new sales opportunity (deal) for the active tenant."""
    uow = SqlAlchemyUnitOfWork(db)
    async with uow:
        deal = Deal(
            tenant_id=tenant_id,
            customer_id=payload.customer_id,
            assigned_rep_id=payload.assigned_rep_id,
            stage_id=payload.stage_id,
            pipeline_id=payload.pipeline_id,
            title=payload.title,
            value=payload.value,
            win_probability=payload.win_probability,
            expected_close_date=payload.expected_close_date,
            status="open"
        )
        deal.validate_invariants()
        await uow.deals.add(deal)
        await uow.commit()

    return ApiResponse(
        success=True,
        data=DealResponse.model_validate(deal),
        message="Created new sales opportunity deal."
    )


@router.get("/{deal_uuid}", response_model=ApiResponse[DealResponse])
async def get_deal(
    deal_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[DealResponse]:
    """Fetch details of a single sales opportunity deal by UUID."""
    uow = SqlAlchemyUnitOfWork(db)
    deal = await uow.deals.get_by_uuid(tenant_id=tenant_id, deal_uuid=deal_uuid)
    if not deal:
        raise NotFoundError(resource_name="Deal", identifier=deal_uuid)

    return ApiResponse(
        success=True,
        data=DealResponse.model_validate(deal),
        message="Fetched deal record."
    )


@router.get("", response_model=ApiResponse[List[DealResponse]])
async def list_deals(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[DealResponse]]:
    """List all configured deals for the tenant context."""
    from sqlalchemy import select
    stmt = select(Deal).where(Deal.tenant_id == tenant_id)
    result = await db.execute(stmt)
    deals = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[DealResponse.model_validate(d) for d in deals],
        message="Fetched deals successfully."
    )


@router.put("/{deal_uuid}/stage", response_model=ApiResponse[DealResponse])
async def transition_deal_stage(
    deal_uuid: uuid.UUID,
    payload: TransitionDealStageCommand,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[DealResponse]:
    """Transition a deal stage, updating expected close parameters and win probabilities."""
    payload.tenant_id = tenant_id
    payload.deal_uuid = deal_uuid
    
    uow = SqlAlchemyUnitOfWork(db)
    handler = TransitionDealStageCommandHandler(uow)
    deal = await handler.handle(payload)

    return ApiResponse(
        success=True,
        data=DealResponse.model_validate(deal),
        message="Transitioned sales opportunity deal stage."
    )

from typing import List
