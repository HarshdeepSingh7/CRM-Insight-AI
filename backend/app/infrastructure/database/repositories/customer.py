import uuid
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.core.interfaces.repositories import ICustomerRepository
from app.domain.customer.entities import Customer
from app.domain.customer.specifications import BaseSpecification


class SqlAlchemyCustomerRepository(ICustomerRepository):
    """SQLAlchemy implementation of Customer repository."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_uuid(self, tenant_id: int, customer_uuid: uuid.UUID) -> Optional[Customer]:
        """Fetches active customer strictly within the specified tenant boundary."""
        stmt = select(Customer).where(
            and_(
                Customer.tenant_id == tenant_id,
                Customer.uuid == customer_uuid,
                Customer.deleted_at == None
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_specification(
        self, tenant_id: int, spec: BaseSpecification, skip: int = 0, limit: int = 100
    ) -> List[Customer]:
        """Fetches customers filtered by Specification query logic within a tenant."""
        stmt = (
            select(Customer)
            .where(
                and_(
                    Customer.tenant_id == tenant_id,
                    Customer.deleted_at == None,
                    spec.to_expression()
                )
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add(self, customer: Customer) -> Customer:
        """Add new Customer entity to database session context."""
        self.session.add(customer)
        return customer

    async def remove(self, customer: Customer) -> None:
        """Soft delete customer profile."""
        customer.deleted_at = datetime.utcnow()
        customer.status = "deleted"
        self.session.add(customer)
        await self.session.flush()
from datetime import datetime
