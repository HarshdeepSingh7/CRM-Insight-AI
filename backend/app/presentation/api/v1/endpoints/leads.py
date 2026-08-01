import uuid
from typing import List, Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.sales import LeadCreate, LeadResponse
from app.schemas.customer import CustomerResponse
from app.application.sales.commands import ConvertLeadCommand, ConvertLeadCommandHandler
from app.domain.sales.entities import Lead


router = APIRouter()


@router.post("", response_model=ApiResponse[LeadResponse], status_code=status.HTTP_201_CREATED)
async def create_lead(
    payload: LeadCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[LeadResponse]:
    """Create a new marketing lead in the CRM system."""
    uow = SqlAlchemyUnitOfWork(db)
    async with uow:
        lead = Lead(
            tenant_id=tenant_id,
            first_name=payload.first_name,
            last_name=payload.last_name,
            email=payload.email,
            company_name=payload.company_name,
            phone_number=payload.phone_number,
            lead_source_id=payload.lead_source_id,
            assigned_rep_id=payload.assigned_rep_id,
            status="new"
        )
        await uow.leads.add(lead)
        await uow.commit()

    return ApiResponse(
        success=True,
        data=LeadResponse.model_validate(lead),
        message="Created new marketing lead."
    )


@router.get("/{lead_uuid}", response_model=ApiResponse[LeadResponse])
async def get_lead(
    lead_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[LeadResponse]:
    """Fetch details of a single marketing lead by UUID."""
    uow = SqlAlchemyUnitOfWork(db)
    lead = await uow.leads.get_by_uuid(tenant_id=tenant_id, lead_uuid=lead_uuid)
    if not lead:
        raise NotFoundError(resource_name="Lead", identifier=lead_uuid)

    return ApiResponse(
        success=True,
        data=LeadResponse.model_validate(lead),
        message="Fetched lead record."
    )


@router.get("", response_model=ApiResponse[List[LeadResponse]])
async def list_leads(
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[LeadResponse]]:
    """List all leads for the tenant context."""
    from sqlalchemy import select
    stmt = select(Lead).where(Lead.tenant_id == tenant_id)
    result = await db.execute(stmt)
    leads = list(result.scalars().all())
    return ApiResponse(
        success=True,
        data=[LeadResponse.model_validate(l) for l in leads],
        message="Fetched lead records."
    )


@router.put("/{lead_uuid}", response_model=ApiResponse[LeadResponse])
async def update_lead(
    lead_uuid: uuid.UUID,
    payload: LeadCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[LeadResponse]:
    """Update details of an existing marketing lead."""
    uow = SqlAlchemyUnitOfWork(db)
    lead = await uow.leads.get_by_uuid(tenant_id=tenant_id, lead_uuid=lead_uuid)
    if not lead:
        raise NotFoundError(resource_name="Lead", identifier=lead_uuid)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lead, field, value)
    db.add(lead)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=LeadResponse.model_validate(lead),
        message="Marketing lead updated successfully."
    )


@router.put("/{lead_uuid}/status", response_model=ApiResponse[LeadResponse])
async def update_lead_status(
    lead_uuid: uuid.UUID,
    status_str: str,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[LeadResponse]:
    """Qualify lead by transitioning status code."""
    uow = SqlAlchemyUnitOfWork(db)
    lead = await uow.leads.get_by_uuid(tenant_id=tenant_id, lead_uuid=lead_uuid)
    if not lead:
        raise NotFoundError(resource_name="Lead", identifier=lead_uuid)

    lead.status = status_str
    db.add(lead)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=LeadResponse.model_validate(lead),
        message="Marketing lead status updated."
    )


@router.post("/{lead_uuid}/convert", response_model=ApiResponse[CustomerResponse])
async def convert_lead(
    lead_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[CustomerResponse]:
    """Qualifies and converts a lead into an active Customer record."""
    command = ConvertLeadCommand(
        tenant_id=tenant_id,
        lead_uuid=lead_uuid
    )
    uow = SqlAlchemyUnitOfWork(db)
    handler = ConvertLeadCommandHandler(uow)
    customer = await handler.handle(command)

    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Lead qualified and successfully converted to Customer."
    )
