import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.repositories.customer import customer_repository
from app.domain.customer.entities import Customer
from app.schemas.customer import CustomerCreate, CustomerUpdate


class CustomerService:
    """Business logic dealing with Customer Profiles."""

    async def get_by_uuid(self, db: AsyncSession, customer_uuid: uuid.UUID) -> Customer:
        """Fetch active customer or raise 404 error."""
        customer = await customer_repository.get_by_uuid(db, record_uuid=customer_uuid)
        if not customer:
            raise NotFoundError(resource_name="Customer", identifier=customer_uuid)
        return customer

    async def get_multi(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> List[Customer]:
        """Fetch range of active customer records."""
        return await customer_repository.get_multi(db, skip=skip, limit=limit)

    async def create(self, db: AsyncSession, *, obj_in: CustomerCreate) -> Customer:
        """Register a new customer profile."""
        return await customer_repository.create(db, obj_in=obj_in)

    async def update(
        self, db: AsyncSession, *, customer_uuid: uuid.UUID, obj_in: CustomerUpdate
    ) -> Customer:
        """Update an existing customer profile."""
        customer = await self.get_by_uuid(db, customer_uuid)
        return await customer_repository.update(db, db_obj=customer, obj_in=obj_in)

    async def remove(self, db: AsyncSession, *, customer_uuid: uuid.UUID) -> Customer:
        """Soft delete a customer profile."""
        customer = await self.get_by_uuid(db, customer_uuid)
        await customer_repository.remove(db, id=customer.id)
        return customer

    async def search(
        self, db: AsyncSession, *, query: str, skip: int = 0, limit: int = 100
    ) -> List[Customer]:
        """Perform text matching search over customer files."""
        return await customer_repository.search(db, query=query, skip=skip, limit=limit)


customer_service = CustomerService()
