import uuid
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.presentation.api.dependencies.auth import get_current_active_user, RoleChecker
from app.presentation.api.dependencies.tenant import get_tenant_id
from app.infrastructure.database.session import get_async_db
from app.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from app.domain.customer.specifications import ActiveCustomerSpecification, CustomerByNameSpecification
from app.schemas.base import ApiResponse
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.schemas.crm import ActivityCreate, ActivityResponse, CompanyResponse
from app.application.customers.commands.create_customer import (
    CreateCustomerCommand,
    CreateCustomerCommandHandler
)
from app.application.crm.commands import (
    LogActivityCommand,
    LogActivityCommandHandler,
    MergeDuplicateCustomersCommand,
    MergeDuplicateCustomersCommandHandler
)
from app.core.exceptions import NotFoundError

router = APIRouter()

# Reusable role guards
require_write_role = RoleChecker(allowed_roles=["Administrator", "Sales Representative"])
require_read_role = RoleChecker(allowed_roles=["Administrator", "Sales Representative", "Marketing Manager"])


@router.get("", response_model=ApiResponse[List[CustomerResponse]])
async def list_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    search: Optional[str] = Query(default=None),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_read_role)
) -> ApiResponse[List[CustomerResponse]]:
    """List active customers for a tenant, supporting search specifications."""
    uow = SqlAlchemyUnitOfWork(db)
    
    if search:
        spec = CustomerByNameSpecification(search)
    else:
        spec = ActiveCustomerSpecification()
        
    customers = await uow.customers.list_by_specification(
        tenant_id=tenant_id, spec=spec, skip=skip, limit=limit
    )
    
    return ApiResponse(
        success=True,
        data=[CustomerResponse.model_validate(c) for c in customers],
        message="Fetched active customer records."
    )


@router.get("/{customer_uuid}", response_model=ApiResponse[CustomerResponse])
async def get_customer(
    customer_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_read_role)
) -> ApiResponse[CustomerResponse]:
    """Fetch details of a single customer profile by UUID, within tenant boundaries."""
    uow = SqlAlchemyUnitOfWork(db)
    customer = await uow.customers.get_by_uuid(tenant_id=tenant_id, customer_uuid=customer_uuid)
    if not customer:
        raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Fetched customer record."
    )


@router.post("", response_model=ApiResponse[CustomerResponse], status_code=status.HTTP_201_CREATED)
async def create_customer(
    payload: CustomerCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_write_role)
) -> ApiResponse[CustomerResponse]:
    """Create a new customer profile using application Command Handler and Unit of Work."""
    uow = SqlAlchemyUnitOfWork(db)
    command = CreateCustomerCommand(
        tenant_id=tenant_id,
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        phone_number=payload.phone_number,
        company_id=payload.company_id,
        assigned_rep_id=payload.assigned_rep_id
    )
    
    handler = CreateCustomerCommandHandler(uow)
    customer = await handler.handle(command)
    
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Created new customer profile."
    )


@router.put("/{customer_uuid}", response_model=ApiResponse[CustomerResponse])
async def update_customer(
    customer_uuid: uuid.UUID,
    payload: CustomerUpdate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_write_role)
) -> ApiResponse[CustomerResponse]:
    """Update properties of an existing customer profile."""
    uow = SqlAlchemyUnitOfWork(db)
    customer = await uow.customers.get_by_uuid(tenant_id=tenant_id, customer_uuid=customer_uuid)
    if not customer:
        raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        
    # Update properties in transaction session context
    from app.repositories.customer import customer_repository # Backward compatibility logic for updates
    # We update the properties directly inside the UoW session
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)
    db.add(customer)
    await uow.commit()

    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Customer record updated successfully."
    )


@router.delete("/{customer_uuid}", response_model=ApiResponse[None])
async def delete_customer(
    customer_uuid: uuid.UUID,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_write_role)
) -> ApiResponse[None]:
    """Soft delete customer profile."""
    uow = SqlAlchemyUnitOfWork(db)
    customer = await uow.customers.get_by_uuid(tenant_id=tenant_id, customer_uuid=customer_uuid)
    if not customer:
        raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        
    await uow.customers.remove(customer)
    await uow.commit()
    
    return ApiResponse(
        success=True,
        data=None,
        message="Soft deleted customer profile."
    )


# =========================================================================
# ADDITIONAL CRM MODULE ENDPOINTS
# =========================================================================

@router.post("/merge", response_model=ApiResponse[None])
async def merge_duplicate_customers(
    payload: MergeDuplicateCustomersCommand,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_write_role)
) -> ApiResponse[None]:
    """Merge duplicate customer records (moves timeline activities, addresses, and contacts)."""
    # Enforce current tenant constraint
    payload.tenant_id = tenant_id
    uow = SqlAlchemyUnitOfWork(db)
    handler = MergeDuplicateCustomersCommandHandler(uow)
    await handler.handle(payload)
    
    return ApiResponse(
        success=True,
        data=None,
        message="Duplicate customer records merged successfully."
    )


@router.get("/{customer_uuid}/timeline", response_model=ApiResponse[List[ActivityResponse]])
async def get_customer_activity_timeline(
    customer_uuid: uuid.UUID,
    limit: int = Query(default=50, ge=1, le=200),
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_read_role)
) -> ApiResponse[List[ActivityResponse]]:
    """Retrieve chronological activity timeline feed logs (calls, emails, meetings)."""
    uow = SqlAlchemyUnitOfWork(db)
    customer = await uow.customers.get_by_uuid(tenant_id=tenant_id, customer_uuid=customer_uuid)
    if not customer:
        raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        
    activities = await uow.activities.list_timeline(tenant_id=tenant_id, customer_id=customer.id, limit=limit)
    return ApiResponse(
        success=True,
        data=[ActivityResponse.model_validate(act) for act in activities],
        message="Customer timeline logs loaded successfully."
    )


@router.post("/{customer_uuid}/activities", response_model=ApiResponse[ActivityResponse], status_code=status.HTTP_201_CREATED)
async def log_customer_activity(
    customer_uuid: uuid.UUID,
    payload: ActivityCreate,
    tenant_id: int = Depends(get_tenant_id),
    db: AsyncSession = Depends(get_async_db),
    current_user: Any = Depends(require_write_role)
) -> ApiResponse[ActivityResponse]:
    """Log a new interaction activity (call, email, meeting) on a customer profile timeline."""
    uow = SqlAlchemyUnitOfWork(db)
    customer = await uow.customers.get_by_uuid(tenant_id=tenant_id, customer_uuid=customer_uuid)
    if not customer:
        raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        
    command = LogActivityCommand(
        tenant_id=tenant_id,
        customer_id=customer.id,
        user_id=current_user.id,
        activity_type=payload.activity_type,
        subject=payload.subject,
        notes=payload.notes,
        details_json=payload.details_json
    )
    handler = LogActivityCommandHandler(uow)
    activity = await handler.handle(command)
    
    return ApiResponse(
        success=True,
        data=ActivityResponse.model_validate(activity),
        message="Interaction activity logged on customer timeline."
    )

from app.presentation.api.dependencies.auth import RoleChecker
