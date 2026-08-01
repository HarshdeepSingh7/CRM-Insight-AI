import uuid
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.core.exceptions import NotFoundError
from app.schemas.base import ApiResponse
from app.schemas.crm import CompanyCreate, CompanyUpdate, CompanyResponse
from app.application.crm.commands import CreateCompanyCommand, CreateCompanyCommandHandler

router = APIRouter()


@router.get("", response_model=ApiResponse[List[CompanyResponse]])
async def search_companies(
    search: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[List[CompanyResponse]]:
    """Search companies by name or industry, isolated to tenant boundary."""
    uow = SqlAlchemyUnitOfWork(db)
    if search:
        companies = await uow.companies.search(tenant_id=tenant_id, query=search, skip=skip, limit=limit)
    else:
        # Default fetch all active
        stmt = select(Company).where(and_(Company.tenant_id == tenant_id, Company.deleted_at == None)).offset(skip).limit(limit)
        result = await db.execute(stmt)
        companies = list(result.scalars().all())

    return ApiResponse(
        success=True,
        data=[CompanyResponse.model_validate(c) for c in companies],
        message="Fetched company records."
    )


@router.get("/{company_uuid}", response_model=ApiResponse[CompanyResponse])
async def get_company(
    company_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[CompanyResponse]:
    """Fetch details of a single company profile by UUID."""
    uow = SqlAlchemyUnitOfWork(db)
    company = await uow.companies.get_by_uuid(tenant_id=tenant_id, company_uuid=company_uuid)
    if not company:
        raise NotFoundError(resource_name="Company", identifier=company_uuid)

    return ApiResponse(
        success=True,
        data=CompanyResponse.model_validate(company),
        message="Fetched company record."
    )


@router.post("", response_model=ApiResponse[CompanyResponse], status_code=status.HTTP_201_CREATED)
async def create_company(
    payload: CompanyCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[CompanyResponse]:
    """Create a new corporate client company in the CRM system."""
    uow = SqlAlchemyUnitOfWork(db)
    command = CreateCompanyCommand(
        tenant_id=tenant_id,
        name=payload.name,
        industry=payload.industry,
        website=payload.website,
        revenue_bracket=payload.revenue_bracket
    )
    handler = CreateCompanyCommandHandler(uow)
    company = await handler.handle(command)

    return ApiResponse(
        success=True,
        data=CompanyResponse.model_validate(company),
        message="Created corporate client company."
    )


@router.put("/{company_uuid}", response_model=ApiResponse[CompanyResponse])
async def update_company(
    company_uuid: uuid.UUID,
    payload: CompanyUpdate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[CompanyResponse]:
    """Update properties of an existing company profile."""
    uow = SqlAlchemyUnitOfWork(db)
    company = await uow.companies.get_by_uuid(tenant_id=tenant_id, company_uuid=company_uuid)
    if not company:
        raise NotFoundError(resource_name="Company", identifier=company_uuid)
        
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(company, field, value)
    db.add(company)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=CompanyResponse.model_validate(company),
        message="Company profile updated successfully."
    )


@router.delete("/{company_uuid}", response_model=ApiResponse[None])
async def delete_company(
    company_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(get_current_active_user)
) -> ApiResponse[None]:
    """Soft delete a corporate client company profile."""
    uow = SqlAlchemyUnitOfWork(db)
    company = await uow.companies.get_by_uuid(tenant_id=tenant_id, company_uuid=company_uuid)
    if not company:
        raise NotFoundError(resource_name="Company", identifier=company_uuid)

    await uow.companies.remove(company)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=None,
        message="Soft deleted company profile."
    )

from sqlalchemy import select, and_
from app.domain.crm.entities import Company
