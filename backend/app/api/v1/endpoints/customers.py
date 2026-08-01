import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_user, RoleChecker
from app.core.database import get_db
from app.domain.security.entities import User
from app.schemas.base import ApiResponse
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerResponse
from app.services.customer import customer_service

router = APIRouter()

# Reusable role guards
require_write_role = Depends(RoleChecker(allowed_roles=["Administrator", "Sales Representative"]))
require_read_role = Depends(RoleChecker(allowed_roles=["Administrator", "Sales Representative", "Marketing Manager"]))


@router.get("", response_model=ApiResponse[List[CustomerResponse]])
async def list_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    search: Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_read_role)
) -> ApiResponse[List[CustomerResponse]]:
    """List active customers with optional search filtering."""
    if search:
        customers = await customer_service.search(db, query=search, skip=skip, limit=limit)
    else:
        customers = await customer_service.get_multi(db, skip=skip, limit=limit)
        
    return ApiResponse(
        success=True,
        data=[CustomerResponse.model_validate(c) for c in customers],
        message="Customer list fetched successfully."
    )


@router.get("/{customer_uuid}", response_model=ApiResponse[CustomerResponse])
async def get_customer(
    customer_uuid: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_read_role)
) -> ApiResponse[CustomerResponse]:
    """Fetch details of a single customer profile by UUID."""
    customer = await customer_service.get_by_uuid(db, customer_uuid=customer_uuid)
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Customer record fetched successfully."
    )


@router.post("", response_model=ApiResponse[CustomerResponse], status_code=status.HTTP_201_CREATED)
async def create_customer(
    customer_in: CustomerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_write_role)
) -> ApiResponse[CustomerResponse]:
    """Create a new customer profile."""
    customer = await customer_service.create(db, obj_in=customer_in)
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Customer record registered successfully."
    )


@router.put("/{customer_uuid}", response_model=ApiResponse[CustomerResponse])
async def update_customer(
    customer_uuid: uuid.UUID,
    customer_in: CustomerUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_write_role)
) -> ApiResponse[CustomerResponse]:
    """Update properties of an existing customer profile."""
    customer = await customer_service.update(db, customer_uuid=customer_uuid, obj_in=customer_in)
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Customer record updated successfully."
    )


@router.delete("/{customer_uuid}", response_model=ApiResponse[CustomerResponse])
async def delete_customer(
    customer_uuid: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_write_role)
) -> ApiResponse[CustomerResponse]:
    """Soft delete a customer profile."""
    customer = await customer_service.remove(db, customer_uuid=customer_uuid)
    return ApiResponse(
        success=True,
        data=CustomerResponse.model_validate(customer),
        message="Customer record soft-deleted successfully."
    )
